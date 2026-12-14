# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard advise`: a read-only health check that says what to do next and why.

advise(root) opens files for reading only. It never writes, renames, deletes, runs project code or calls the
network. (A test fingerprints a whole project before and after and requires the two to be identical.)
The checks themselves are done by the kp26kit core: freeze.status, hashing.verify_sums, report.check_report.
An AI model, if one is configured and the person asks for it, may only turn the finished list of findings
into plain-language advice; it cannot add findings and is shown no project data.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from ..freeze import MATCHES, status
from ..hashing import verify_sums
from ..report import check_report
from .config import CONFIG_NAME
from .orcid import orcid_problem
from .privacy import find_secrets
from .study import StudyError, read_study

LOCK = "freeze/FREEZE.json"
LEVELS = ("FAIL", "WARN", "OK", "INFO")
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", "wizard_drafts", ".venv", "venv"}
HABITS = {1: "1 Freeze the plan first", 2: "2 One master seed", 3: "3 Fingerprint everything",
          4: "4 Code writes every number", 5: "5 Proof first", 6: "6 Report everything", 0: "Safety"}


@dataclass(frozen=True)
class Finding:
    level: str
    habit: int
    message: str
    next_step: str = ""

    def __str__(self) -> str:
        line = f"[{self.level:4}] ({HABITS[self.habit]}) {self.message}"
        return line + (f"\n        next: {self.next_step}" if self.next_step else "")


def _text_files(root: Path, limit: int = 1_000_000):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if p.is_file() and not (SKIP_DIRS & set(rel.parts)) and p.stat().st_size <= limit:
            try:
                yield rel.as_posix(), p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue


def _gitignored(root: Path, name: str) -> bool:
    gi = root / ".gitignore"
    return gi.is_file() and name in [ln.strip() for ln in gi.read_text(encoding="utf-8").splitlines()]


def advise(root: str | Path = ".") -> list[Finding]:
    """Inspect a project and return findings, most serious first. Reads only."""
    root = Path(root)
    out: list[Finding] = []
    add = lambda *a: out.append(Finding(*a))  # noqa: E731

    # ---- habit 1: the plan and the freeze
    study = None
    if (root / "study.yaml").is_file():
        try:
            study = read_study(root / "study.yaml")
        except StudyError as e:
            add("FAIL", 1, f"study.yaml cannot be read: {e}", "Fix that line; keep to 'key: value' and '  - item' lines.")
    else:
        add("WARN", 1, "No study.yaml.", "Run: python -m kp26kit wizard init")
    plan = root / "PLAN.md"
    if not plan.is_file():
        add("FAIL", 1, "No PLAN.md: there is no written plan to freeze.", "Run: python -m kp26kit wizard init, then fill in PLAN.md.")
    else:
        text = plan.read_text(encoding="utf-8")
        blanks = len(re.findall(r"(?m)^.*:\*\*\s*\.\.\.\s*$|^\.\.\.$|FILL IN", text))
        if blanks:
            add("WARN", 1, f"PLAN.md still has {blanks} unfilled line(s) ('...').", "Fill in every section before freezing.")
    lock = root / LOCK
    frozen = lock.is_file()
    if frozen:
        try:
            state, changes = status(root, LOCK)
            data = json.loads(lock.read_text(encoding="utf-8"))
        except (ValueError, KeyError, OSError) as e:
            state, changes, data = None, [], {}
            add("FAIL", 1, f"{LOCK} cannot be read ({type(e).__name__}).", "Restore the lock file from git; do not edit it by hand.")
        if state == MATCHES:
            add("OK", 1, f"{state}: {len(data.get('files', {}))} frozen file(s), merkle_root {data.get('merkle_root', '')[:16]}...",
                "Make sure this merkle_root is also written in your OSF registration or Zenodo record.")
        elif state:
            shown = "; ".join(changes[:6]) + (" ..." if len(changes) > 6 else "")
            add("FAIL", 1, f"{state}: {shown}",
                "If the change is a mistake, restore the file(s). If it is intended, write it in DEVIATIONS.md; "
                "a new freeze is a new version, never a silent replacement.")
        if study and data.get("master_seed") is not None and study.get("master_seed") != data.get("master_seed"):
            add("FAIL", 2, f"study.yaml master_seed ({study.get('master_seed')}) differs from the lock ({data.get('master_seed')}).",
                "The master seed never changes after the freeze. Restore study.yaml.")
    elif plan.is_file():
        add("WARN", 1, "The plan is not frozen yet (no freeze/FREEZE.json).",
            "When PLAN.md is complete and before opening the real data: python -m kp26kit wizard lock")

    # ---- habit 2: seeds
    if study is not None:
        if study.get("dev_seed") is None:
            add("WARN", 2, "study.yaml has no dev_seed.", "Add a development seed that is different from the master seed.")
        elif study.get("dev_seed") == study.get("master_seed"):
            add("FAIL", 2, "The development seed equals the master seed (two-seed rule broken).",
                "Use a separate development seed so practice data can never equal registered data.")
        if frozen and study.get("master_seed") is None:
            add("FAIL", 2, "Frozen, but study.yaml has no master_seed.", "The master seed is the freeze date as YYYYMMDD.")
    seeds_file = root / "results" / "seeds.json"
    if (root / "results" / "facts.json").is_file() and not seeds_file.is_file():
        add("WARN", 2, "results/facts.json exists but the run did not save its seeds.", "Save the seeds used with every run (results/seeds.json).")

    # ---- habit 3: fingerprints
    if (root / "SHA256SUMS.txt").is_file():
        try:
            problems = verify_sums(root)
        except (ValueError, OSError) as e:
            problems = [f"UNREADABLE SHA256SUMS.txt ({type(e).__name__})"]
        if problems:
            shown = "; ".join(problems[:6]) + (" ..." if len(problems) > 6 else "")
            add("FAIL", 3, f"{len(problems)} file(s) do not match SHA256SUMS.txt: {shown}",
                "Find out why they changed before refreshing the checksum file (python -m kp26kit sums .).")
        else:
            add("OK", 3, "Every file listed in SHA256SUMS.txt matches its fingerprint.")
    else:
        add("WARN", 3, "No SHA256SUMS.txt.", "Before publishing: python -m kp26kit sums .")

    # ---- habit 4: code writes every number
    facts_file, report = root / "results" / "facts.json", root / "results" / "REPORT.md"
    trace = root / "results" / "REPORT.md.trace.json"
    if report.is_file():
        if not (trace.is_file() and facts_file.is_file()):
            add("FAIL", 4, "results/REPORT.md has no trace or no facts file: its numbers cannot be checked.",
                "Render it from the template: python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md")
        else:
            try:
                problems = check_report(report.read_text(encoding="utf-8"), json.loads(trace.read_text(encoding="utf-8")),
                                        json.loads(facts_file.read_text(encoding="utf-8")))
            except (ValueError, KeyError, TypeError) as e:
                problems = [f"UNREADABLE trace or facts ({type(e).__name__})"]
            if problems:
                add("FAIL", 4, f"The report has {len(problems)} number problem(s): " + "; ".join(problems[:5]),
                    "Never edit numbers by hand. Rerun the analysis and render the report again.")
            else:
                add("OK", 4, "Every number in results/REPORT.md is traced to a computed fact and unchanged.")
    elif facts_file.is_file():
        add("INFO", 4, "Facts are computed but no report is rendered yet.",
            "python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md")
    if seeds_file.is_file():
        try:
            label = json.loads(seeds_file.read_text(encoding="utf-8")).get("label")
        except ValueError:
            label = None
        if label != "CONFIRMATORY":
            add("WARN", 6, "results/seeds.json is not labelled CONFIRMATORY, so results/ may hold a practice run.",
                "Practice runs belong in results/dev/. The real run is: python src/main.py --confirmatory (after the freeze).")
    elif (root / "results" / "dev" / "facts.json").is_file() and not facts_file.is_file():
        add("INFO", 6, "Only practice (EXPLORATORY) results exist so far, in results/dev/.",
            "They are practice, not findings. The real run is: python src/main.py --confirmatory (after the freeze).")

    # ---- habit 5: proof first
    tests = sorted(p.name for p in (root / "tests").glob("test_*.py")) if (root / "tests").is_dir() else []
    if not tests:
        add("FAIL", 5, "No tests: nothing proves the pipeline works before its results count.",
            "Add a known-answer check and a null check (wizard init writes tests/test_known_answer.py).")
    else:
        joined = " ".join((root / "tests" / t).read_text(encoding="utf-8", errors="replace") for t in tests)
        if not re.search(r"known[_ ]answer|planted", joined, re.I):
            add("WARN", 5, "Tests exist, but none looks like a known-answer or planted-effect check.",
                "Add a test that plants a known answer and requires the code to find it.")
        if not re.search(r"null|placebo|nothing", joined, re.I):
            add("WARN", 5, "No null or placebo check found in the tests.", "Add a test where nothing is planted and nothing may be found.")
        if re.search(r"known[_ ]answer|planted", joined, re.I) and re.search(r"null|placebo|nothing", joined, re.I):
            add("OK", 5, f"{len(tests)} test file(s), with known-answer and null checks.", "Run them: python -m unittest discover -s tests")

    # ---- habit 6: report everything
    missing = [n for n in ("DECISIONS.md", "DEVIATIONS.md", "ISSUES.md") if not (root / n).is_file()]
    if missing:
        add("WARN", 6, f"Missing public log(s): {', '.join(missing)}.", "Create them, even if empty: an empty DEVIATIONS.md is a claim that nothing changed.")
    wlog = root / "logs" / "WIZARD_LOG.jsonl"
    if wlog.is_file():
        n = sum(1 for ln in wlog.read_text(encoding="utf-8").splitlines() if ln.strip())
        add("INFO", 6, f"The Wizard's AI log has {n} entr{'y' if n == 1 else 'ies'} (logs/WIZARD_LOG.jsonl).",
            "Say in your report that an AI drafted code, and keep this log in the repository.")

    # ---- safety: secrets, config, citation
    for rel, text in _text_files(root):
        found = find_secrets(text)
        if found and rel != CONFIG_NAME:
            kinds = ", ".join(sorted({k for k, _ in found}))
            add("FAIL", 0, f"{rel} contains what looks like a secret ({kinds}).",
                "Remove it, then revoke that key at the provider: a key that was ever saved in a project should be treated as leaked.")
    cfg = root / CONFIG_NAME
    if cfg.is_file():
        if not _gitignored(root, CONFIG_NAME):
            add("FAIL", 0, f"{CONFIG_NAME} is not in .gitignore.", f"Add a line '{CONFIG_NAME}' to .gitignore before any commit.")
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
            data = data if isinstance(data, dict) else {}
            if data.get("api_key"):
                add("FAIL", 0, f"{CONFIG_NAME} holds an API key. A key in a project file is ignored and is one `git add` from public.",
                    "Move it to the ANTHROPIC_API_KEY environment variable, delete it from the file, and revoke it if it was ever shared.")
            refused = sorted(k for k in data if k in ("api_url", "api_key_env", "local_url") or (k == "redact" and data[k] is not True))
            if refused:
                add("WARN", 0, f"{CONFIG_NAME} tries to set {', '.join(refused)}. A project file may not: these lines are ignored.",
                    "If you did not write them, treat this project as untrusted. Your own settings live in ~/.kp26kit/wizard_config.json.")
        except ValueError:
            add("WARN", 0, f"{CONFIG_NAME} is not valid JSON.", "Fix it or delete it; the Wizard then works in manual mode.")
    if not any((root / n).is_file() for n in ("LICENSE", "LICENSE.md", "LICENCE", "LICENCE.md", "LICENSE.txt")):
        add("WARN", 0, "No LICENSE file.", "Without a licence nobody may legally reuse the work. Add one before publishing.")
    if not (root / "CITATION.cff").is_file():
        add("WARN", 0, "No CITATION.cff.", "Add one so others can cite the work (wizard init writes a starter).")
    if study and study.get("orcid"):
        problem = orcid_problem(str(study["orcid"]))
        if problem:
            add("FAIL", 0, f"The ORCID iD in study.yaml is not valid: {problem}.", "Copy it again from orcid.org.")
    elif study is not None:
        add("INFO", 0, "No ORCID iD in study.yaml.", "A free ORCID iD (orcid.org/register) ties the work to you; see: wizard publish --service orcid")

    order = {lv: i for i, lv in enumerate(LEVELS)}
    return sorted(out, key=lambda f: (order[f.level], f.habit or 9))


# The advisory board: the same findings, seated by who would raise them. No seat can add a finding of its own;
# each one only groups what advise() checked and adds the questions a reviewer in that seat always asks.
SEATS = (
    ("Hypothesis seat", (1,), "Is the plan clear enough to be proved wrong?",
     ("What exact result would make you say you were wrong?",
      "Could someone else run this plan without asking you anything?")),
    ("Methods seat", (2, 5), "Would the method find the answer if it were there, and nothing if it were not?",
     ("Which known-answer case did the code get right before the real run?",
      "Is any practice item also in the real data?")),
    ("Integrity seat", (3, 4), "Is every file and every number what it claims to be?",
     ("Which number in the report could not be recomputed from the saved outputs?",
      "Where, outside this folder, is the fingerprint of the frozen plan written down?")),
    ("Publishing seat", (6,), "Is everything reported, including what failed?",
     ("Which result are you least keen to show, and is it in the report?",
      "Is every change since the freeze written in DEVIATIONS.md?")),
    ("Safety and ethics seat", (0,), "Could this hurt someone, leak something, or be unusable by others?",
     ("Who could be harmed by this project or its results, and what have you done about it?",
      "Is any personal data, key or token in a file that will be published?")),
)
DEVILS_ADVOCATE = ("Devil's advocate seat", "What is the strongest reason to doubt this result?",
                   ("What other explanation fits the same numbers?",
                    "If the result had come out the other way, would you have reported it the same way?",
                    "What did you look at before the plan was frozen?"))


def board(findings) -> list[dict]:
    """Seat the findings. Every finding sits in exactly one seat; the devil's advocate only asks questions."""
    out = []
    for name, habits, asks, questions in SEATS:
        mine = [f for f in findings if f.habit in habits]
        worst = next((lv for lv in LEVELS if any(f.level == lv for f in mine)), "OK")
        out.append({"seat": name, "asks": asks, "verdict": worst, "findings": mine, "questions": list(questions)})
    name, asks, questions = DEVILS_ADVOCATE
    out.append({"seat": name, "asks": asks, "verdict": "ASKS", "findings": [], "questions": list(questions)})
    return out


def format_board(findings) -> str:
    lines = ["THE ADVISORY BOARD (the same checks as `wizard advise`, grouped by who would raise them)"]
    for seat in board(findings):
        lines.append(f"\n== {seat['seat']} [{seat['verdict']}]: {seat['asks']}")
        lines += [f"  {line}" for f in seat["findings"] for line in str(f).split("\n")]
        if not seat["findings"] and seat["verdict"] != "ASKS":
            lines.append("  (nothing to report from the automatic checks)")
        lines += [f"  ? {q}" for q in seat["questions"]]
    lines.append(f"\n{summary(findings)}. Nothing was changed.")
    lines.append("Lines with ? are questions for you. No program can answer them, and no check here has.")
    return "\n".join(lines)


def summary(findings) -> str:
    counts = {lv: sum(f.level == lv for f in findings) for lv in LEVELS}
    return f"{counts['FAIL']} to fix, {counts['WARN']} to improve, {counts['OK']} in order, {counts['INFO']} note(s)"


def format_findings(findings) -> str:
    return "\n".join(str(f) for f in findings) + f"\n\n{summary(findings)}. Nothing was changed."
