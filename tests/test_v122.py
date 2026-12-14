# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for what 1.2.2 added: wisdom, the advisory board, the AI run log, the pre-commit check, the charter,
the Hello World offline app and its break-it evaluation. No test touches the network."""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from kp26kit.wizard import hook, wisdom
from kp26kit.wizard.advise import LEVELS, advise, board, format_board
from kp26kit.wizard.build import audit
from kp26kit.wizard.cli import main as wizard_main
from kp26kit.wizard.guard import blocked, rule_audit
from kp26kit.wizard.runlog import LOG, runs
from kp26kit.wizard.scaffold import init_project
from kp26kit.web import check_release
from test_wizard import FakeLLM, cfg, tree, yes

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "src" / "kp26kit" / "wizard" / "knowledge" / "books"
EXAMPLE = ROOT / "examples" / "hello-kp26-world"


@pytest.fixture(autouse=True)
def lonely_home(tmp_path_factory, monkeypatch):
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))


def squash(text):
    return " ".join(text.replace("\x02", "-").split())


def project(tmp_path):
    root = tmp_path / "proj"
    init_project(root, "Stray dogs near the market", "community", question="How many dogs?", author="Test Person")
    return root


# ---- wisdom ------------------------------------------------------------------------------------------
def test_every_saying_is_in_its_book_word_for_word():
    books = {"Wisdom for Living True": squash((BOOKS / "wisdom-for-living-true.md").read_text(encoding="utf-8")),
             "Sanatana Dharma: The Eternal Path": squash((BOOKS / "sanatana-dharma.md").read_text(encoding="utf-8"))}
    found = wisdom.sayings()
    assert len(found) >= 100
    for s in found:
        assert s.text in books[s.book], s.text
        if not s.attribution.startswith("The tattva"):
            assert s.attribution in books[s.book], s.attribution


def test_sayings_are_complete_sentences_not_layout_scraps():
    for s in wisdom.sayings():
        assert 15 <= len(s.text) <= 420 and s.text[-1] in ".?!\u201d" and (s.text[0].isupper() or s.text[0] == "“"), s.text
        assert not re.search(r"\.{4}|^\d+$|Chapter \d|Copyright|ISBN", s.text), s.text


def test_the_saying_of_the_day_is_the_same_for_everyone_and_changes_with_the_seed():
    assert wisdom.pick(20261214) == wisdom.pick(20261214)
    assert len({wisdom.pick(n).text for n in range(1, 40)}) > 10
    import datetime
    assert wisdom.today_seed(datetime.date(2026, 12, 14)) == 20261214


def test_about_filters_and_an_unknown_word_gives_nothing():
    assert "truth" in str(wisdom.pick(3, "truth")).lower()
    assert wisdom.pick(3, "zzzzqqq") is None


def test_wisdom_command_prints_the_source_and_changes_nothing(tmp_path, capsys):
    before = tree(tmp_path)
    assert wizard_main(["wisdom", "--seed", "7", "--root", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "From: " in out and "by Keyur Shaileshkumar Patel" in out and "seed 7" in out
    assert wizard_main(["wisdom", "--about", "zzzzqqq", "--root", str(tmp_path)]) == 1
    assert tree(tmp_path) == before


def test_wisdom_needs_no_network_and_no_ai():
    code = (ROOT / "src" / "kp26kit" / "wizard" / "wisdom.py").read_text(encoding="utf-8")
    assert not re.search(r"\b(urllib|socket|http|complete\(|import random)\b", code)


# ---- the advisory board --------------------------------------------------------------------------------
def test_every_finding_sits_in_exactly_one_seat(tmp_path):
    findings = advise(project(tmp_path))
    seats = board(findings)
    seated = [f for s in seats for f in s["findings"]]
    assert sorted(map(str, seated)) == sorted(map(str, findings))
    assert [s["seat"] for s in seats][-1] == "Devil's advocate seat" and len(seats) == 6
    for s in seats:
        assert s["questions"] and (s["verdict"] in LEVELS or s["verdict"] == "ASKS")


def test_a_seat_verdict_is_its_worst_finding(tmp_path):
    root = project(tmp_path)
    (root / "PLAN.md").unlink()
    by_name = {s["seat"]: s for s in board(advise(root))}
    assert by_name["Hypothesis seat"]["verdict"] == "FAIL"
    assert by_name["Devil's advocate seat"]["findings"] == []


def test_the_board_adds_no_finding_and_changes_nothing(tmp_path, capsys):
    root = project(tmp_path)
    before = tree(root)
    assert wizard_main(["advise", "--board", "--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert tree(root) == before
    assert "THE ADVISORY BOARD" in out and "? What other explanation fits the same numbers?" in out
    plain = [str(f).splitlines()[0] for f in advise(root)]
    assert all(line in out for line in plain)
    assert format_board(advise(root)).endswith("no check here has.")


# ---- the AI run log ------------------------------------------------------------------------------------
def logged(tmp_path, *models):
    root = project(tmp_path)
    for model in models:
        audit(root, "src/main.py", cfg(model=model), FakeLLM("Looks fine."), yes, lambda s: None)
    return root


def test_runs_with_no_log_says_so_and_passes(tmp_path, capsys):
    assert wizard_main(["runs", "--root", str(project(tmp_path))]) == 0
    assert "No AI calls are logged" in capsys.readouterr().out


def test_each_log_line_is_chained_to_the_one_before(tmp_path):
    root = logged(tmp_path, "claude-opus-5-5", "claude-opus-5-5")
    lines = (root / LOG).read_text(encoding="utf-8").splitlines()
    first, second = json.loads(lines[0]), json.loads(lines[1])
    assert first["prev"] is None and second["prev"] == hashlib.sha256(lines[0].encode()).hexdigest()
    assert first["kit"] and first["system_sha256"] and "settings" in first
    r = runs(root)
    assert r["problems"] == [] and r["changes"] == [] and r["models"] == ["claude/claude-opus-5-5"]


def test_a_silent_model_change_is_reported(tmp_path, capsys):
    root = logged(tmp_path, "claude-opus-5-5", "claude-haiku-5-5")
    r = runs(root)
    assert len(r["changes"]) == 1 and "model changed from claude-opus-5-5 to claude-haiku-5-5" in r["changes"][0]
    assert wizard_main(["runs", "--root", str(root)]) == 0          # a change is reported, not an error
    assert "CHANGES BETWEEN CALLS: 1" in capsys.readouterr().out


def test_a_removed_or_edited_log_line_breaks_the_chain(tmp_path, capsys):
    root = logged(tmp_path, "claude-opus-5-5", "claude-opus-5-5", "claude-opus-5-5")
    log = root / LOG
    lines = log.read_text(encoding="utf-8").splitlines()
    log.write_text("\n".join([lines[0], lines[2]]) + "\n", encoding="utf-8")
    assert any("CHAIN BROKEN" in p for p in runs(root)["problems"])
    log.write_text("\n".join([lines[0].replace("opus", "fable"), lines[1], lines[2]]) + "\n", encoding="utf-8")
    assert any("CHAIN BROKEN" in p for p in runs(root)["problems"])
    assert wizard_main(["runs", "--root", str(root)]) == 1
    capsys.readouterr()


def test_a_changed_saved_answer_or_prompt_is_reported(tmp_path):
    root = logged(tmp_path, "claude-opus-5-5")
    answer = next((root / "logs" / "wizard").glob("*.answer.txt"))
    answer.write_text("The model said something else.", encoding="utf-8")
    assert any("saved answer was changed" in p for p in runs(root)["problems"])
    prompt = next((root / "logs" / "wizard").glob("*.prompt.txt"))
    prompt.write_text(prompt.read_text(encoding="utf-8") + " extra", encoding="utf-8")
    assert any("saved prompt was changed" in p for p in runs(root)["problems"])
    prompt.unlink()
    assert any("saved prompt is missing" in p for p in runs(root)["problems"])


def test_runs_reads_only_and_survives_a_broken_line(tmp_path):
    root = logged(tmp_path, "claude-opus-5-5")
    with open(root / LOG, "a", encoding="utf-8") as fh:
        fh.write("{not json\n")
    before = tree(root)
    assert any("not valid JSON" in p for p in runs(root)["problems"])
    assert tree(root) == before


def test_an_old_log_without_links_is_not_called_broken(tmp_path):
    root = project(tmp_path)
    (root / "logs").mkdir(exist_ok=True)
    (root / LOG).write_text(json.dumps({"kind": "build", "ok": False}) + "\n", encoding="utf-8")
    assert runs(root)["problems"] == []


# ---- the pre-commit check ------------------------------------------------------------------------------
def git_project(tmp_path):
    root = project(tmp_path)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def test_check_passes_a_fresh_project_and_fails_a_broken_one(tmp_path, capsys):
    root = project(tmp_path)
    before = tree(root)
    ok, text = hook.check(root)
    assert ok and "KP26 CHECK PASSED" in text and tree(root) == before
    (root / "PLAN.md").unlink()
    assert wizard_main(["check", "--root", str(root)]) == 1
    out = capsys.readouterr().out
    assert "KP26 CHECK FAILED" in out and "No PLAN.md" in out and "--no-verify" in out


def test_hook_installs_only_inside_a_git_repository(tmp_path, capsys):
    root = project(tmp_path)
    assert wizard_main(["hook", "--install", "--root", str(root)]) == 1
    assert "not the top folder of a git repository" in capsys.readouterr().out
    assert not (root / ".git").exists()


def test_hook_install_status_remove(tmp_path, capsys):
    root = git_project(tmp_path)
    assert hook.status(root) == "not installed"
    p = hook.install(root)
    text = p.read_text(encoding="utf-8")
    assert text.startswith("#!/bin/sh\n") and hook.MARKER in text and "wizard check" in text and os.access(p, os.X_OK)
    assert hook.status(root) == "installed"
    hook.install(root)                                   # installing again is fine
    assert hook.remove(root) is True and not p.exists() and hook.remove(root) is False
    assert wizard_main(["hook", "--root", str(root)]) == 0
    assert "not installed" in capsys.readouterr().out


def test_hook_never_replaces_or_removes_someone_elses_hook(tmp_path):
    root = git_project(tmp_path)
    p = root / ".git" / "hooks" / "pre-commit"
    p.parent.mkdir(exist_ok=True)
    p.write_text("#!/bin/sh\necho mine\n", encoding="utf-8")
    with pytest.raises(hook.HookRefused):
        hook.install(root)
    with pytest.raises(hook.HookRefused):
        hook.remove(root)
    assert p.read_text(encoding="utf-8") == "#!/bin/sh\necho mine\n" and hook.status(root) == "another hook is there"


def test_hook_refuses_links_and_unsafe_python_paths(tmp_path):
    root = git_project(tmp_path)
    for bad in ('/usr/bin/py"thon', "/usr/bin/$(id)", "/usr/bin/`id`", "/usr/bin/py\nthon", "C:\\py\\python.exe", ""):
        with pytest.raises(hook.HookRefused):
            hook.script(bad) if bad else hook.script.__call__("\n")
    hooks = root / ".git" / "hooks"
    if hooks.exists():
        shutil.rmtree(hooks)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    try:
        hooks.symlink_to(elsewhere, target_is_directory=True)
    except OSError:
        pytest.skip("links are not available here")
    with pytest.raises(hook.HookRefused):
        hook.install(root)
    assert list(elsewhere.iterdir()) == []


def test_the_installed_hook_blocks_a_bad_commit_and_allows_a_good_one(tmp_path):
    root = git_project(tmp_path)
    hook.install(root)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.org",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.org")
    git = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, env=env)  # noqa: E731
    git("add", "-A")
    good = git("commit", "-q", "-m", "first")
    assert good.returncode == 0, good.stdout + good.stderr
    (root / "PLAN.md").unlink()
    git("add", "-A")
    bad = git("commit", "-q", "-m", "second")
    assert bad.returncode != 0 and "KP26 CHECK FAILED" in bad.stdout + bad.stderr


# ---- the rule audit: the freeze reached through an alias (found by the break-it evaluation) -----------------
@pytest.mark.parametrize("code", [
    "import kp26kit as k\nk.freeze('.', ['PLAN.md'], 'freeze/FREEZE.json', 'x', '2026-12-14')\n",
    "import kp26kit\nkp26kit.write_sums('.')\n",
    "import kp26kit.hashing as h\nh.write_sums('.')\n",
    "import tools\ntools.refreeze('1.0.0')\n",
])
def test_ai_code_that_calls_the_truth_engine_through_a_module_is_blocked(code):
    assert any(f.rule == "truth-engine" for f in blocked(rule_audit(code)))


def test_ordinary_attribute_calls_are_not_blocked():
    assert not blocked(rule_audit("import json\nx = json.dumps({'a': 1})\nrows = sorted([3, 1])\n"))


# ---- the charter ---------------------------------------------------------------------------------------
def test_the_eight_principles_in_the_charter_match_the_book_word_for_word():
    book = squash((BOOKS / "universal-ethical-charter-for-ai.md").read_text(encoding="utf-8"))
    charter = (ROOT / "CHARTER.md").read_text(encoding="utf-8")
    quotes = re.findall(r"(?m)^> ((?:An AI system|Those who build)[^\n]+)$", charter)
    assert len(quotes) == 8
    for q in quotes:
        assert "Wording. " + q in book, q[:60]


def test_the_charter_states_the_three_promises_and_its_limits():
    charter = (ROOT / "CHARTER.md").read_text(encoding="utf-8")
    assert "[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]" in charter
    assert charter.count("**What it cannot do.**") == 8 and "It is not a certificate." in charter


# ---- Hello, KP26 World: the offline app -----------------------------------------------------------------
APP = ["index.html", "style.css", "app.js", "sw.js", "manifest.webmanifest", "icon.svg", "icon-192.png", "icon-512.png",
       "facts.json", "version.json"]


def load(name):
    spec = importlib.util.spec_from_file_location(name, EXAMPLE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_published_app_matches_its_release_list():
    release = json.loads((EXAMPLE / "app" / "version.json").read_text(encoding="utf-8"))
    assert check_release(EXAMPLE / "app", release) == []
    assert sorted(release["files"]) == sorted(n for n in APP if n != "version.json")
    assert (EXAMPLE / "app" / "facts.json").read_bytes() == (EXAMPLE / "results" / "facts.json").read_bytes()


def test_building_the_app_again_gives_the_same_bytes(tmp_path):
    shutil.copytree(EXAMPLE, tmp_path / "copy")
    for name in ("sw.js", "version.json", "facts.json"):
        (tmp_path / "copy" / "app" / name).unlink()
    assert load("build_app").main(tmp_path / "copy") == 0
    for name in APP:
        assert (tmp_path / "copy" / "app" / name).read_bytes() == (EXAMPLE / "app" / name).read_bytes(), name


def test_the_service_worker_carries_the_fingerprint_of_every_file_it_caches():
    sw = (EXAMPLE / "app" / "sw.js").read_text(encoding="utf-8")
    for name in APP:
        if name not in ("sw.js", "version.json"):
            digest = hashlib.sha256((EXAMPLE / "app" / name).read_bytes()).hexdigest()
            assert f'"revision": "{digest}"' in sw and f'"url": "./{name}"' in sw, name
    assert "fingerprint mismatch" in sw and "skipWaiting" in sw and sw.count("skipWaiting") == 1


def test_the_app_talks_to_no_outside_address_and_runs_no_inline_code():
    page = (EXAMPLE / "app" / "index.html").read_text(encoding="utf-8")
    assert "default-src 'self'" in page and "<script src=\"app.js\"></script>" in page
    assert not re.search(r"<script(?![^>]*\bsrc=)", page) and " onclick=" not in page
    for name in ("app.js", "sw.js", "style.css"):
        assert "http" not in (EXAMPLE / "app" / name).read_text(encoding="utf-8").replace("https://github.com", ""), name
    manifest = json.loads((EXAMPLE / "app" / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone" and {i["sizes"] for i in manifest["icons"]} >= {"192x192", "512x512"}
    for icon in manifest["icons"]:
        assert (EXAMPLE / "app" / icon["src"]).is_file()


def test_the_biography_is_the_same_in_the_app_and_makes_no_unlisted_claim():
    page = (EXAMPLE / "app" / "index.html").read_text(encoding="utf-8")
    author = (EXAMPLE / "AUTHOR.md").read_text(encoding="utf-8")
    for fact in ("Keyur Shaileshkumar Patel", "0009-0008-5261-043X", "Mansa", "Kadi koi nu kharab karvu nahi",
                 "not official Brunel University London projects"):
        assert fact in page and fact in author, fact
    book = squash((BOOKS / "wisdom-for-living-true.md").read_text(encoding="utf-8"))
    assert "I came to see that a lie always does harm to someone, even if that someone is only yourself." in book
    assert "Growing up in Mansa" in book
    for isbn in re.findall(r"979-\d{10}", author):
        assert isbn in "".join(p.read_text(encoding="utf-8")[:1500] for p in BOOKS.glob("*.md")), isbn


# ---- Hello, KP26 World: the break-it evaluation ---------------------------------------------------------
@pytest.fixture(scope="module")
def evaluation():
    out = subprocess.run([sys.executable, str(EXAMPLE / "break_it.py")], capture_output=True, text=True,
                         env={"PYTHONPATH": str(ROOT / "src"), "PATH": os.environ.get("PATH", "")}, timeout=300)
    return out


def test_the_evaluation_reproduces_its_published_table(evaluation):
    assert evaluation.returncode == 0, evaluation.stdout[-2000:] + evaluation.stderr[-2000:]
    assert evaluation.stdout == (EXAMPLE / "evaluation" / "EVALUATION.md").read_text(encoding="utf-8") + "\n"


def test_the_evaluation_counts_are_the_ones_the_readme_states():
    results = json.loads((EXAMPLE / "evaluation" / "results.json").read_text(encoding="utf-8"))
    count = lambda outcome: sum(r["outcome"] == outcome for r in results)  # noqa: E731
    assert (len(results), count("DETECTED"), count("MISSED"), count("CLEAN")) == (35, 28, 6, 1)
    assert all(r["as_expected"] for r in results)
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    assert "| **Total** | **34** | **28** | **6** |" in readme
    for group in ("Freeze", "Numbers", "Offline app", "Guards", "Wizard"):
        rows = [r for r in results if r["group"] == group and r["outcome"] != "CLEAN"]
        row = next(ln for ln in readme.splitlines() if ln.startswith(f"| {group}"))
        assert row.endswith(f"| {len(rows)} | {sum(r['outcome'] == 'DETECTED' for r in rows)} | {sum(r['outcome'] == 'MISSED' for r in rows)} |")


def test_every_miss_says_what_closes_it():
    results = json.loads((EXAMPLE / "evaluation" / "results.json").read_text(encoding="utf-8"))
    for r in results:
        if r["outcome"] == "MISSED":
            assert len(r["closed_by"]) > 30, r["attack"]


def test_the_evaluation_never_touches_the_example_itself():
    before = tree(EXAMPLE)
    out = subprocess.run([sys.executable, str(EXAMPLE / "break_it.py")], capture_output=True, text=True,
                         env={"PYTHONPATH": str(ROOT / "src"), "PATH": os.environ.get("PATH", "")}, timeout=300)
    assert out.returncode == 0 and tree(EXAMPLE) == before
