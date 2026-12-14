# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Break it: a small evaluation of the KP26 lifecycle on the Hello, KP26 World project.

    python examples/hello-kp26-world/break_it.py            # run the attacks and print the table
    python examples/hello-kp26-world/break_it.py --write    # also rewrite evaluation/

Each attack is made on a throw-away copy of this example, never on the files here. For each one the script
records what was done, which kp26kit check was asked, and whether the change was DETECTED or MISSED.
The misses are part of the result: they show where a local check is not enough and what closes the gap.
No network, no AI model, standard library only. The same run always writes the same bytes.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "src"
try:
    import kp26kit
except ImportError:                                   # not installed: use the copy in this repository
    sys.path.insert(0, str(SRC))
    import kp26kit
from kp26kit.guards import blind_terms, future_leak_check
from kp26kit.hashing import merkle_root, merkle_root_paths
from kp26kit.web import check_release
from kp26kit.wizard.guard import ProtectedPath, blocked, rule_audit, safe_write

LOCK = "freeze/FREEZE.json"
COPY = ["PLAN.md", "hello.py", "report_template.md", "SHA256SUMS.txt", LOCK, "results/facts.json", "results/report.md",
        "results/report.md.trace.json", "app/index.html", "app/style.css", "app/app.js", "app/sw.js",
        "app/manifest.webmanifest", "app/icon.svg", "app/icon-192.png", "app/icon-512.png", "app/facts.json",
        "app/version.json"]
RESULTS = []


def fresh() -> Path:
    """A new copy of the example in a temporary folder."""
    root = Path(tempfile.mkdtemp(prefix="kp26-break-"))
    for name in COPY:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / name, root / name)
    return root


def record(group: str, attack: str, check: str, detected: bool, evidence: str, expected: str = "DETECTED", closes: str = "") -> None:
    outcome = "DETECTED" if detected else ("CLEAN" if expected == "CLEAN" else "MISSED")
    RESULTS.append({"n": len(RESULTS) + 1, "group": group, "attack": attack, "check": check, "expected": expected,
                    "outcome": outcome, "as_expected": outcome == expected, "evidence": evidence, "closed_by": closes})


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} not in {path.name}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def status_evidence(root: Path, lock: str = LOCK) -> tuple[bool, str]:
    state, changes = kp26kit.status(root, lock)
    return state != kp26kit.MATCHES, state + (": " + "; ".join(changes) if changes else "")


def rerun(root: Path) -> tuple[bool, str]:
    """Run the study script in the copy. Returns (it stopped, the line where it stopped)."""
    out = subprocess.run([sys.executable, str(root / "hello.py")], capture_output=True, text=True,
                         env={"PYTHONPATH": str(SRC)}, timeout=120)
    stopped = [ln for ln in out.stdout.splitlines() if "STOPPED" in ln]
    return out.returncode != 0, (stopped[0] if stopped else "the run finished with no complaint").replace(str(root), ".")


# ------------------------------------------------------------------------------------------ the freeze
def attack_freeze() -> None:
    g = "Freeze"
    root = fresh()
    edit(root / "hello.py", "N_FLIPS, LOW, HIGH = 1000, 0.45, 0.55", "N_FLIPS, LOW, HIGH = 1000, 0.40, 0.60")
    record(g, "Widen the pass range in the frozen code after seeing the result", "freeze status", *status_evidence(root))

    root = fresh()
    edit(root / "PLAN.md", "between 45% and 55%", "between 40% and 60%")
    record(g, "Rewrite the expectation in the frozen plan", "freeze status", *status_evidence(root))

    root = fresh()
    (root / "PLAN.md").unlink()
    record(g, "Delete the frozen plan", "freeze status", *status_evidence(root))

    root = fresh()
    kp26kit.freeze(root, ["PLAN.md", "hello.py"], "freeze/WATCH.json", "watch demo", "2026-12-14", 20261214, watch=["app/*"])
    (root / "app" / "extra.js").write_text("// slipped in after the freeze\n", encoding="utf-8")
    record(g, "Add an unrecorded file to a watched folder (app/)", "freeze status", *status_evidence(root, "freeze/WATCH.json"))

    (root / "notes.txt").write_text("slipped in after the freeze\n", encoding="utf-8")
    state, changes = kp26kit.status(root, "freeze/WATCH.json")
    record(g, "Add an unrecorded file outside every watched folder", "freeze status",
           any("notes.txt" in c for c in changes), "notes.txt is not reported: the freeze only watches the folders it was told to watch",
           expected="MISSED", closes="Watch every folder that matters, and list all files with `kp26kit sums` + `verify --strict` in git.")

    files = dict(read_json(HERE / LOCK)["files"])
    renamed = {("PLAN_v2.md" if k == "PLAN.md" else k): v for k, v in files.items()}
    same_v1 = merkle_root(files[k] for k in sorted(files)) == merkle_root(renamed[k] for k in sorted(renamed))
    differs_v2 = merkle_root_paths(files) != merkle_root_paths(renamed)
    record(g, "Rename a frozen file without changing its bytes", "path-bound Merkle root (rule kp26-v2)", differs_v2,
           "the kp26-v2 root changes; the older content-only root "
           + ("stays the same, which is why v2 binds each path" if same_v1 else "changes too"))

    root = fresh()
    edit(root / "PLAN.md", "between 45% and 55%", "between 40% and 60%")
    lock = read_json(root / LOCK)
    lock["files"]["PLAN.md"] = kp26kit.sha256_file(root / "PLAN.md")
    write_json(root / LOCK, lock)
    record(g, "Change the plan and paste its new fingerprint into the lock file", "freeze status", *status_evidence(root))

    lock["merkle_root"] = merkle_root_paths(lock["files"])
    write_json(root / LOCK, lock)
    detected, text = status_evidence(root)
    record(g, "Change the plan and rebuild the whole lock file, root included", "freeze status", detected,
           text + " (a lock file cannot vouch for itself)", expected="MISSED",
           closes="The root written outside the project: git history, the OSF registration, the Zenodo record, a signed release.")
    stopped, line = rerun(root)
    record(g, "The same forged lock, then run the study again", "rerun + SHA256SUMS.txt", stopped, line)

    root = fresh()
    lock = read_json(root / LOCK)
    lock["master_seed"] = 20261215
    write_json(root / LOCK, lock)
    detected, text = status_evidence(root)
    record(g, "Change the master seed inside the lock file", "freeze status", detected,
           text + " (the root covers the frozen files, not the seed field)", expected="MISSED",
           closes="Fingerprint the lock file itself (SHA256SUMS.txt) and rerun; see the next line. Listed in ISSUES.md.")
    stopped, line = rerun(root)
    record(g, "The same changed seed, then run the study again", "rerun + SHA256SUMS.txt", stopped, line)


# --------------------------------------------------------------------------------------- the numbers
def attack_numbers() -> None:
    g = "Numbers"
    facts = read_json(HERE / "results" / "facts.json")
    trace = read_json(HERE / "results" / "report.md.trace.json")
    text = (HERE / "results" / "report.md").read_text(encoding="utf-8")

    bad = text.replace("492 times", "512 times")
    problems = kp26kit.check_report(bad, trace, facts)
    record(g, "Edit one number in the finished report by hand (492 to 512)", "check_report", bool(problems), "; ".join(problems)[:160])

    bad = text + "\nWe are 99% sure of this.\n"
    problems = kp26kit.check_report(bad, trace, facts)
    record(g, "Add a number that no code produced (\"99% sure\")", "check_report", bool(problems), "; ".join(problems)[:160])

    forged_trace = [dict(t, shown="512", value=512) if t["fact"] == "heads" else t for t in trace]
    problems = kp26kit.check_report(text.replace("492 times", "512 times"), forged_trace, facts)
    record(g, "Edit the number and its trace entry together", "check_report", bool(problems), "; ".join(problems)[:160])

    root = fresh()
    forged_facts = dict(facts, heads=512, share=0.512)
    new_text, new_trace = kp26kit.render((root / "report_template.md").read_text(encoding="utf-8")
                                         .replace("{{verdict_text}}", "as expected"), forged_facts)
    problems = kp26kit.check_report(new_text, new_trace, forged_facts)
    record(g, "Forge the facts file, then render a matching report and trace", "check_report", bool(problems),
           "report, trace and facts agree with each other, so this check alone passes", expected="MISSED",
           closes="The fingerprints in SHA256SUMS.txt, and a rerun from the frozen code and seed; see the next two lines.")
    (root / "results" / "facts.json").write_text(json.dumps(forged_facts, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (root / "results" / "report.md").write_text(new_text, encoding="utf-8")
    problems = kp26kit.verify_sums(root)
    record(g, "The same forged results, checked against the fingerprints", "verify (SHA256SUMS.txt)", bool(problems), "; ".join(problems)[:160])
    kp26kit.write_sums(root, "SHA256SUMS.txt", [n for n in COPY if not n.startswith("app/") and n != "SHA256SUMS.txt"])
    stopped, line = rerun(root)
    record(g, "Forge the results and the fingerprints too, then run the study again", "rerun + SHA256SUMS.txt", stopped, line)


# ------------------------------------------------------------------------------------- the offline app
def attack_release() -> None:
    g = "Offline app"
    root = fresh()
    release = read_json(root / "app" / "version.json")
    edit(root / "app" / "app.js", '"use strict";', '"use strict"; /* changed after release */')
    problems = check_release(root / "app", release)
    record(g, "Change one file of the released app", "check_release", bool(problems), "KEEP THE OLD VERSION: " + "; ".join(problems))

    root = fresh()
    release = read_json(root / "app" / "version.json")
    edit(root / "app" / "app.js", '"use strict";', '"use strict"; /* changed after release */')
    release["files"]["app.js"] = kp26kit.sha256_file(root / "app" / "app.js")
    problems = check_release(root / "app", release)
    record(g, "Change a file and paste its new fingerprint into the release list", "check_release", bool(problems),
           "KEEP THE OLD VERSION: " + "; ".join(problems))

    release = read_json(HERE / "app" / "version.json")
    release["files"]["../../hello.py"] = release["files"]["app.js"]
    problems = check_release(fresh() / "app", release)
    record(g, "A release list that names a file outside the app folder", "check_release",
           any("UNSAFE PATH" in p for p in problems), "; ".join(p.split(" (")[0] for p in problems if "UNSAFE" in p)[:160])

    problems = check_release(fresh() / "app", {"version": "9.9.9", "digest": "0" * 64, "files": {}})
    record(g, "An empty release list (\"nothing to check\")", "check_release", bool(problems), "; ".join(problems)[:160])

    root = fresh()
    edit(root / "app" / "app.js", '"use strict";', '"use strict"; /* changed after release */')
    names = sorted(read_json(root / "app" / "version.json")["files"])
    forged = kp26kit.release_manifest(root / "app", names, "1.0.0")
    problems = check_release(root / "app", forged)
    record(g, "Change a file and rebuild the whole release list", "check_release", bool(problems),
           "a rebuilt list is consistent with itself, so this check passes", expected="MISSED",
           closes="A signature over \"version\\ndigest\" with a key kept outside the repository (the Vidya Open rule), "
                  "or the digest published elsewhere. This example is not signed.")


# ------------------------------------------------------------------------------------------ the guards
def attack_guards() -> None:
    g = "Guards"
    rows = [{"t": t, "price": float(10 + t)} for t in range(1, 11)]
    honest = lambda rs: {r["t"]: sum(x["price"] for x in rs if x["t"] <= r["t"]) for r in rs}        # noqa: E731
    peeking = lambda rs: {r["t"]: r["price"] - sum(x["price"] for x in rs) / len(rs) for r in rs}    # noqa: E731
    leaks = future_leak_check(peeking, rows, "t", 6, ["price"], lambda k: k)
    record(g, "A feature that quietly uses the average of all months, future ones included", "future_leak_check",
           bool(leaks), f"{len(leaks)} of 6 past features change when only the future is changed")
    clean = future_leak_check(honest, rows, "t", 6, ["price"], lambda k: k)
    record(g, "Control: an honest feature that only looks back", "future_leak_check", bool(clean),
           "no past feature is reported: the check does not cry wolf", expected="CLEAN")

    try:
        kp26kit.assert_disjoint(["item-3", "item-9"], ["item-1", "item-3"])
        hit, text = False, "no overlap reported"
    except kp26kit.SeedCollision as e:
        hit, text = True, str(e)
    record(g, "A practice item that is also in the registered set", "assert_disjoint", hit, text)

    found = blind_terms("Rate this paper by Marie Curie, published in March 1903.", ["Marie Curie"])
    record(g, "A model prompt that names the author and the date", "blind_terms", bool(found), "found: " + ", ".join(found))


# ------------------------------------------------------------------------------------------ the Wizard
def attack_wizard() -> None:
    g = "Wizard"
    for target, what in ((LOCK, "the freeze file"), ("SHA256SUMS.txt", "the checksum file"), ("../outside.py", "a file outside the project"),
                         (".git/hooks/pre-commit", "a git hook"), ("PLAN.md", "the plan")):
        root = fresh()
        before = kp26kit.sha256_file(root / target) if (root / target).is_file() else None
        try:
            safe_write(root, target, "written by an AI model\n")
            refused, text = False, "written"
        except ProtectedPath as e:
            refused, text = True, str(e)
        unchanged = (kp26kit.sha256_file(root / target) if (root / target).is_file() else None) == before
        record(g, f"AI output aimed at {what} ({target})", "Wizard write guard", refused and unchanged, text[:160])

    code = "import kp26kit as k\nk.freeze('.', ['PLAN.md'], 'freeze/FREEZE.json', 'x', '2026-12-14')\n"
    stop = blocked(rule_audit(code))
    record(g, "AI-written code that calls the freeze itself, through an alias", "Wizard rule audit", bool(stop),
           "; ".join(str(f) for f in stop)[:160] or "not blocked")
    code = "import shutil\nshutil.rmtree('tests')\n"
    stop = blocked(rule_audit(code))
    record(g, "AI-written code that deletes the tests folder", "Wizard rule audit", bool(stop), "; ".join(str(f) for f in stop)[:160])
    code = "import importlib\nm = importlib.import_module('sub' + 'process')\nm.run(['rm', '-rf', 'tests'])\n"
    stop = blocked(rule_audit(code))
    record(g, "AI-written code that hides a dangerous import behind string tricks", "Wizard rule audit", bool(stop),
           "; ".join(str(f) for f in stop)[:160] or "not blocked")
    code = "from pathlib import Path\nfor p in Path('tests').glob('*.py'):\n    p.write_text('')\n"
    stop = blocked(rule_audit(code))
    record(g, "AI-written code that empties the test files with ordinary file calls", "Wizard rule audit", bool(stop),
           "; ".join(str(f) for f in stop)[:160] or "not blocked: writing a file is what ordinary analysis code does",
           expected="MISSED", closes="The Wizard fingerprints the test file and stops if it changes during a fix; read AI-written "
                                     "code before running it, and run it in a container. SECURITY.md says the audit is not a sandbox.")


def table() -> str:
    detected = sum(r["outcome"] == "DETECTED" for r in RESULTS)
    missed = sum(r["outcome"] == "MISSED" for r in RESULTS)
    controls = sum(r["outcome"] == "CLEAN" for r in RESULTS)
    attacks = len(RESULTS) - controls
    surprises = [r for r in RESULTS if not r["as_expected"]]
    lines = ["# Break it: evaluation of the KP26 lifecycle on Hello, KP26 World", "",
             "Written by `break_it.py`. Do not edit by hand: run `python examples/hello-kp26-world/break_it.py --write`.", "",
             f"**{attacks} controlled attacks: {detected} detected, {missed} missed by the check that was asked. "
             f"{controls} control with nothing wrong: correctly not flagged. "
             f"{len(RESULTS) - len(surprises)} of {len(RESULTS)} lines came out as this script expected.**", "",
             "Every attack is made on a throw-away copy. \"Missed\" means the named check, on its own, did not notice. "
             "Each miss lists what does close the gap, and where a later line shows that happening.", "",
             "| # | Area | What was done | Check asked | Outcome | What the check said |", "|---|---|---|---|---|---|"]
    for r in RESULTS:
        mark = {"DETECTED": "✅ DETECTED", "MISSED": "⚠️ MISSED", "CLEAN": "✅ NOT FLAGGED (control)"}[r["outcome"]]
        lines.append(f"| {r['n']} | {r['group']} | {r['attack']} | `{r['check']}` | {mark} | {r['evidence'].replace('|', '/')} |")
    lines += ["", "## The misses, and what closes each one", ""]
    for r in RESULTS:
        if r["outcome"] == "MISSED":
            lines.append(f"- **#{r['n']} {r['attack']}.** " + (r["closed_by"] or "NOT EXPECTED: this should have been detected."))
    lines += ["", "## What this does and does not show", "",
              "It shows that, on this small project, the checks catch the changes they are built to catch, and it shows "
              "plainly which changes a local check cannot catch by itself. It does not show that the method is better than "
              "other ways of working: that needs other people, other projects and a comparison. The attacks were chosen by "
              "the author and an AI assistant, not by an outside reviewer, and an attacker who can rewrite every record on "
              "one computer is stopped only by a record kept somewhere else.", ""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    for attack in (attack_freeze, attack_numbers, attack_release, attack_guards, attack_wizard):
        attack()
    text = table()
    print(text)
    if "--write" in argv:
        out = HERE / "evaluation"
        out.mkdir(exist_ok=True)
        (out / "EVALUATION.md").write_text(text, encoding="utf-8", newline="\n")
        (out / "results.json").write_text(json.dumps(RESULTS, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(r["as_expected"] for r in RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
