# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The AI-assisted steps: ask, audit, and build with a self-healing loop.

How `build` works, and where the limits are:

  1. The idea, PLAN.md and the best-matching knowledge passages go into a fixed prompt template.
  2. The model answers with src/main.py and one extra test file.
  3. rule_audit() checks the code with fixed rules. Anything that touches the freeze or checksum files, runs
     shell commands or deletes files is refused and never saved.
  4. safe_write() saves the files (only under src/ and tests/); the previous src/main.py is kept in wizard_drafts/.
  5. The person is asked before any AI-written code is run. Then the tests run.
  6. If they fail, the end of the output goes back to the model for a fix: up to three times. In a fix round
     only src/main.py may change. The tests are locked, so the model cannot pass by weakening them.
  7. Every round is logged in logs/WIZARD_LOG.jsonl with the SHA-256 of the prompt, the answer and each saved file,
     and the full prompt and answer are kept in logs/wizard/.

The model never freezes, never fingerprints and never publishes. If the model cannot be reached, the result says
so (ok=False, mode "manual") and the person gets the manual steps instead. Passing tests means the code runs
and meets its own checks; it does not mean the idea is right. Read the code before freezing it.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from string import Template
from typing import Callable

from .. import __version__
from ..hashing import sha256_bytes, sha256_file
from ..paths import safe_path
from . import knowledge
from .config import destination, is_cloud
from .guard import ProtectedPath, blocked, rule_audit, safe_write
from .llm import LLMResult, complete
from .privacy import CLOUD_WARNING, redact
from .runlog import last_line_sha256

PROMPTS = Path(__file__).resolve().parent / "prompts"
MAX_FIXES = 3
LOG = "logs/WIZARD_LOG.jsonl"
MAIN, IDEA_TEST, FIXED_TEST = "src/main.py", "tests/test_wizard_idea.py", "tests/test_known_answer.py"
_FENCE = re.compile(r"```[ \t]*(?:python|py)?[ \t]*([^\n`]*)\n(.*?)```", re.S)

MANUAL_STEPS = """Manual mode: what to do by hand
  1. Fill in PLAN.md (question, what you expect, what is measured, the pass/fail rule).
  2. Edit src/main.py. Keep run(), known_answer_check() and null_check(); derive every seed with kp26kit.sub_seed.
  3. Run the proof-first checks:   python -m unittest discover -s tests
  4. Ask the health check:         python -m kp26kit wizard advise
  5. Freeze when the plan is done: python -m kp26kit wizard lock"""


def prompt(name: str, **values: str) -> str:
    """Fill prompts/<name>.txt. A missing value is an error, so a prompt can never go out half-filled."""
    return Template((PROMPTS / f"{name}.txt").read_text(encoding="utf-8")).substitute(values)


def system_prompt() -> str:
    return (PROMPTS / "system.txt").read_text(encoding="utf-8")


PREVIEW_CHARS = 600


def cloud_notice(cfg: dict, preview: str | None = None) -> list[str]:
    """The lines shown before a prompt leaves this computer: where it goes, what was refused, what will be sent."""
    lines = ["WARNING: " + CLOUD_WARNING, f"  Destination: {destination(cfg)}"
             + ("   <-- NOT Anthropic's official address; your API key will be sent there" if cfg.get("custom_api_url")
                and cfg.get("provider") == "claude" else "")]
    for item in cfg.get("ignored") or []:
        lines.append(f"  Ignored project setting: {item}")
    if not cfg.get("redact", True):
        lines.append("  REDACTION IS OFF (set in your own settings): e-mails, phone numbers, IDs and keys will be sent as typed.")
    if preview is not None:
        text, counts = redact(preview) if cfg.get("redact", True) else (preview, {})
        removed = ", ".join(f"{k} x{n}" for k, n in sorted(counts.items())) or "nothing"
        lines.append(f"  What will be sent ({len(text)} characters; removed: {removed}). It starts:")
        lines += ["    | " + ln for ln in text[:PREVIEW_CHARS].splitlines()]
        if len(text) > PREVIEW_CHARS:
            lines.append("    | ... (the full text is saved in logs/wizard/ after the call)")
    return lines


def confirm_cloud(cfg: dict, confirm: Callable[[str], bool] | None, say: Callable[[str], None],
                  preview: str | None = None) -> bool:
    """Show the data-leak warning, the destination and a preview before a call that leaves this computer.

    Fails closed: with no way to ask (confirm is None) the answer is no, and nothing is sent."""
    if not is_cloud(cfg):
        return True
    for line in cloud_notice(cfg, preview):
        say(line)
    if confirm is None:
        say("  No confirmation was possible, so nothing was sent.")
        return False
    return bool(confirm(f"Send this request to {destination(cfg)}?"))


def extract_blocks(text: str) -> dict[str, str]:
    """Fenced code blocks by file name: {"src/main.py": code, ...}. An unnamed first block is taken as src/main.py."""
    out: dict[str, str] = {}
    for label, body in _FENCE.findall(text):
        m = re.search(r"((?:src|tests|report|notebooks)/[\w./\-]+)", label)
        name = m.group(1) if m else (MAIN if MAIN not in out and not out else None)
        if name and name not in out:
            out[name] = body.strip("\n") + "\n"
    return out


def log_round(root: Path, entry: dict, res: LLMResult | None, cfg: dict | None = None) -> None:
    """Append one line to the Wizard's log and keep the full prompt and answer beside it. Written by the Wizard, never by the model."""
    (root / "logs" / "wizard").mkdir(parents=True, exist_ok=True)
    if res is not None and res.prompt_sha256:
        entry.update(provider=res.provider, model=res.model, prompt_sha256=res.prompt_sha256,
                     response_sha256=res.response_sha256 or None, redactions=res.redactions or {},
                     system_sha256=sha256_bytes(res.sent_system.encode("utf-8")), kit=__version__,
                     settings={k: (cfg or {}).get(k) for k in ("effort", "max_tokens", "local_seed") if (cfg or {}).get(k) is not None})
        (root / "logs" / "wizard" / f"{res.prompt_sha256[:16]}.prompt.txt").write_text(
            res.sent_system + "\n\n=====\n\n" + res.sent_prompt, encoding="utf-8", newline="\n")
        if res.ok:
            (root / "logs" / "wizard" / f"{res.prompt_sha256[:16]}.answer.txt").write_text(res.text, encoding="utf-8", newline="\n")
    entry.setdefault("when", _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    entry["prev"] = last_line_sha256(root / LOG)      # links this line to the one before it (see runlog.py)
    with open(root / LOG, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


# The only environment variables a test run of AI-written code inherits. Keys, tokens and cloud credentials in
# the person's environment (ANTHROPIC_API_KEY, GITHUB_TOKEN, AWS_*, ...) are not passed on.
ENV_KEEP = ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL",
            "LC_CTYPE", "TZ", "VIRTUAL_ENV")


def clean_env(env: dict | None = None) -> dict:
    """A small environment for running untrusted code: no secrets from the parent, and the same kp26kit on the path."""
    src = os.environ if env is None else env
    out = {k: src[k] for k in ENV_KEEP if k in src}
    out["PYTHONPATH"] = str(Path(__file__).resolve().parents[2])   # the kp26kit that is running now, installed or not
    out["PYTHONDONTWRITEBYTECODE"] = "1"
    out["PYTHONNOUSERSITE"] = "1"
    return out


def _limits(seconds: int):
    """On Linux and macOS: a hard CPU-time limit for the child, and no core dumps. Elsewhere: nothing."""
    try:
        import resource
    except ImportError:
        return None

    def apply():
        try:
            resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds + 5))
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        except (ValueError, OSError):
            pass
    return apply


def run_tests(root: Path, timeout: int = 300) -> tuple[bool, str]:
    """Run the project's tests in a separate Python process. Returns (passed, combined output).

    The child gets a cleaned environment (no API keys or tokens from the parent), no terminal input, a time
    limit and, on Linux and macOS, a CPU limit. This lowers the damage a bad draft can do; it is not a sandbox:
    the code can still read the person's files and use the network. Run unread code in a container or a VM."""
    cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout, env=clean_env(),
                           stdin=subprocess.DEVNULL, preexec_fn=_limits(timeout) if os.name == "posix" else None)
    except subprocess.TimeoutExpired:
        return False, f"TIMEOUT: the tests ran for more than {timeout} seconds"
    out = (p.stdout + "\n" + p.stderr).strip()
    ran = re.search(r"Ran (\d+) test", out)
    if p.returncode == 0 and (not ran or int(ran.group(1)) == 0):
        return False, out + "\nNO TESTS RAN: zero tests is not a pass"
    return p.returncode == 0, out


# ---------------------------------------------------------------------------------------------- ask / audit
def ask(root: str | Path, question: str, cfg: dict, transport=None, confirm=None, say=print, k: int = 3) -> dict:
    """Answer from the knowledge base. With no AI, the passages themselves are the answer."""
    found = knowledge.search(question, k=k, root=root)
    result = {"passages": found, "answer": "", "mode": "manual", "banner": ""}
    if cfg.get("provider", "none") == "none":
        return result
    text = prompt("ask", question=question, knowledge=knowledge.format_passages(found))
    if not confirm_cloud(cfg, confirm, say, text):
        result["banner"] = "[WIZARD: cloud call declined. Showing the passages only.]"
        return result
    res = complete(cfg, system_prompt(), text, transport)
    if res.ok:
        result.update(answer=res.text, mode="ai")
    else:
        result["banner"] = res.banner()
    return result


def audit(root: str | Path, rel: str, cfg: dict, transport=None, confirm=None, say=print) -> dict:
    """Fixed rule checks always; an AI review on top when a model is configured and reachable."""
    root = Path(root)
    code = safe_path(root, rel.replace("\\", "/")).read_text(encoding="utf-8")
    result = {"rules": rule_audit(code), "review": "", "mode": "manual", "banner": ""}
    if cfg.get("provider", "none") == "none":
        return result
    found = knowledge.search("seed collision path traversal hallucinated number freeze leak known answer", k=3, root=root)
    text = prompt("audit", path=rel, code=code, knowledge=knowledge.format_passages(found))
    if not confirm_cloud(cfg, confirm, say, text):
        result["banner"] = "[WIZARD: cloud call declined. Rule checks only.]"
        return result
    res = complete(cfg, system_prompt(), text, transport)
    log_round(root, {"kind": "audit", "file": rel, "file_sha256": sha256_file(root / rel), "ok": res.ok}, res, cfg)
    if res.ok:
        result.update(review=res.text, mode="ai")
    else:
        result["banner"] = res.banner()
    return result


# ---------------------------------------------------------------------------------------------------- build
@dataclass
class BuildResult:
    ok: bool = False                 # True only if AI-written code was saved AND the tests passed
    mode: str = "manual"             # "ai" or "manual"
    rounds: int = 0
    tests: str = "not run"           # "passed", "failed", "not run"
    written: dict = field(default_factory=dict)   # path -> sha256
    message: str = ""
    banner: str = ""
    notes: str = ""
    rule_findings: list = field(default_factory=list)


def build(root: str | Path, idea: str, cfg: dict, transport=None, confirm_cloud_call=None,
          confirm_run: Callable[[str], bool] | None = None, say: Callable[[str], None] = print,
          max_fixes: int = MAX_FIXES) -> BuildResult:
    """Draft code for `idea` with the configured model, test it, and let the model fix its own failures.

    confirm_run(question) must return True before AI-written code is executed; None means "do not run".
    """
    root = Path(root)
    out = BuildResult()
    if not (root / "PLAN.md").is_file() or not (root / MAIN).is_file():
        out.message = "This folder is not a Wizard project yet. Run: python -m kp26kit wizard init"
        return out
    if (root / "freeze" / "FREEZE.json").is_file():
        out.message = ("This project is frozen. Changing src/ now would be a deviation from the freeze. "
                       "Write the reason in DEVIATIONS.md and make a new version instead.")
        return out
    if cfg.get("provider", "none") == "none":
        out.banner, out.message = LLMResult(ok=False).banner(), MANUAL_STEPS
        return out
    plan = (root / "PLAN.md").read_text(encoding="utf-8")
    passages = knowledge.format_passages(knowledge.search(idea + " " + plan[:600], k=3, root=root))
    first = prompt("code", idea=idea, plan=plan, knowledge=passages, current=(root / MAIN).read_text(encoding="utf-8"))
    if not confirm_cloud(cfg, confirm_cloud_call, say, first):
        out.banner, out.message = "[WIZARD: cloud call declined. Nothing was sent.]", MANUAL_STEPS
        return out
    fixed_tests = (root / FIXED_TEST).read_text(encoding="utf-8") if (root / FIXED_TEST).is_file() else ""
    backup = root / "wizard_drafts" / "main.before-wizard.py"
    if not backup.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text((root / MAIN).read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    test_lock: str | None = None
    error = ""

    for round_no in range(1, max_fixes + 2):
        out.rounds = round_no
        current = (root / MAIN).read_text(encoding="utf-8")
        if round_no == 1:
            text = prompt("code", idea=idea, plan=plan, knowledge=passages, current=current)
        else:
            idea_tests = (root / IDEA_TEST).read_text(encoding="utf-8") if (root / IDEA_TEST).is_file() else ""
            text = prompt("fix", idea=idea, error=error[-4000:], current=current,
                          tests=f"{FIXED_TEST}:\n{fixed_tests}\n\n{IDEA_TEST}:\n{idea_tests}")
        res = complete(cfg, system_prompt(), text, transport)
        entry = {"kind": "build" if round_no == 1 else "fix", "round": round_no, "idea_sha256": sha256_bytes(idea.encode("utf-8")),
                 "ok": res.ok, "files": {}, "tests": "not run"}
        if not res.ok:
            entry["error"] = res.error
            log_round(root, entry, res, cfg)
            out.banner = res.banner()
            out.message = (MANUAL_STEPS if round_no == 1 else
                           f"The model stopped answering in fix round {round_no - 1}. The last saved code is still failing its tests.")
            out.mode = "manual" if round_no == 1 else "ai"
            return out
        out.mode = "ai"
        blocks = extract_blocks(res.text)
        notes = res.text.split("NOTES:", 1)
        out.notes = notes[1].strip() if len(notes) == 2 else out.notes
        if MAIN not in blocks:
            entry["error"] = "no src/main.py block in the answer"
            log_round(root, entry, res, cfg)
            error = "Your answer had no fenced block labelled src/main.py. Send the whole file in one ```python src/main.py block."
            continue
        wanted = {MAIN: blocks[MAIN]}
        if round_no == 1 and IDEA_TEST in blocks:
            wanted[IDEA_TEST] = blocks[IDEA_TEST]
        refused = [n for n in blocks if n not in (MAIN, IDEA_TEST)]
        if round_no > 1 and IDEA_TEST in blocks:
            refused.append(IDEA_TEST + " (tests are locked in fix rounds)")
        findings = [(n, f) for n, code in wanted.items() for f in rule_audit(code)]
        out.rule_findings = findings
        stop = [(n, f) for n, f in findings if f.level == "BLOCK"]
        if stop:
            entry.update(error="blocked by rule audit", blocked=[f"{n}: {f}" for n, f in stop])
            log_round(root, entry, res, cfg)
            error = "Your code was refused by the fixed safety rules and was not saved:\n" + "\n".join(f"{n}: {f}" for n, f in stop)
            say(f"round {round_no}: refused by the safety rules ({len(stop)} finding(s)); asking for a corrected version")
            continue
        try:
            for name, code in wanted.items():
                out.written[name] = entry["files"][name] = safe_write(root, name, code)
        except ProtectedPath as e:
            entry["error"] = str(e)
            log_round(root, entry, res, cfg)
            out.message = str(e)
            return out
        if refused:
            entry["ignored"] = refused
        if round_no == 1 and IDEA_TEST in wanted:
            test_lock = out.written[IDEA_TEST]
        say(f"round {round_no}: saved {', '.join(wanted)}")
        if confirm_run is None or not confirm_run("Run this AI-written code and its tests on this computer?"):
            log_round(root, entry, res, cfg)
            out.message = ("AI-written code was saved but NOT run, so nothing is verified. Read src/main.py, then run: "
                           "python -m unittest discover -s tests")
            return out
        if test_lock and (root / IDEA_TEST).is_file() and sha256_file(root / IDEA_TEST) != test_lock:
            entry["error"] = "the locked test file changed"
            log_round(root, entry, res, cfg)
            out.message = f"{IDEA_TEST} changed during the fix loop. Stopping: tests must stay locked."
            return out
        passed, output = run_tests(root)
        out.tests = entry["tests"] = "passed" if passed else "failed"
        log_round(root, entry, res, cfg)
        if passed:
            out.ok = True
            out.message = ("The tests pass. That shows the code runs and meets its own checks, not that the idea is right.\n"
                           "Next: read src/main.py yourself, run `python -m kp26kit wizard audit src/main.py`, "
                           "then freeze with `python -m kp26kit wizard lock`.")
            return out
        error = output
        say(f"round {round_no}: tests failed" + ("; sending the error back for a fix" if round_no <= max_fixes else ""))

    out.message = (f"Still failing after {max_fixes} fix round(s). Nothing is verified. The last attempt is in src/main.py, "
                   f"your original is in wizard_drafts/main.before-wizard.py, and the failing output is below.\n{error[-1500:]}")
    return out
