# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the KP26 Wizard. No test here touches the network: every AI and publishing call uses a fake transport."""
import hashlib
import importlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

import kp26kit
from kp26kit import MATCHES, DEVIATION, status, verify_sums, write_sums
from kp26kit.__main__ import main as kit_main
from kp26kit.wizard import knowledge, publish
from kp26kit.wizard.cli import main as wizard_main
from kp26kit.wizard.config import CONFIG_NAME, ConfigError, load_config, write_config_template
from kp26kit.wizard.guard import ProtectedPath, blocked, check_target, rule_audit, safe_write
from kp26kit.wizard.llm import NO_LLM, WIZARD_ERROR, complete
from kp26kit.wizard.lock import LockRefused, lock
from kp26kit.wizard.orcid import check_character, is_valid, normalise, orcid_problem
from kp26kit.wizard.otla import IDEAS_FILE, start_otla
from kp26kit.wizard.privacy import find_secrets, redact
from kp26kit.wizard.scaffold import DOMAINS, init_project
from kp26kit.wizard.study import StudyError, dump_study, parse_study

# kp26kit.wizard exports functions named advise and build, so the modules are fetched by their full names.
advise_mod = importlib.import_module("kp26kit.wizard.advise")
build_mod = importlib.import_module("kp26kit.wizard.build")
SRC = Path(kp26kit.__file__).resolve().parent
TEMPLATES = SRC / "wizard" / "templates"
FAKE_KEY = "sk-ant-" + "a1B2" * 8          # shaped like a key, built at run time so no key-like text sits in the repository
CLAUDE = {"provider": "claude", "api_key_env": "ANTHROPIC_API_KEY"}


@pytest.fixture(autouse=True)
def lonely_home(tmp_path_factory, monkeypatch):
    """Every test gets an empty home folder, so no real ~/.kp26kit config or knowledge can leak in."""
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    for name in ("ANTHROPIC_API_KEY", "GITHUB_TOKEN", "KP26_GITHUB_TOKEN", "OSF_TOKEN", "ZENODO_TOKEN", "ZENODO_SANDBOX_TOKEN"):
        monkeypatch.delenv(name, raising=False)


def cfg(**kw):
    base = load_config(Path("/nonexistent-kp26"), env={"ANTHROPIC_API_KEY": FAKE_KEY})
    base.update(provider="claude")
    base.update(kw)
    return base


def claude_reply(text, stop="end_turn"):
    return 200, json.dumps({"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": text}],
                            "stop_reason": stop}).encode()


class FakeLLM:
    """Answers in order; records every request."""
    def __init__(self, *answers):
        self.answers, self.calls = list(answers), []

    def __call__(self, url, body, headers, timeout):
        self.calls.append({"url": url, "body": json.loads(body), "headers": headers})
        a = self.answers.pop(0) if self.answers else (500, b"{}")
        if isinstance(a, Exception):
            raise a
        return a if isinstance(a, tuple) else claude_reply(a)


def tree(root):
    """Fingerprint of every file under root: used to prove a command changed nothing."""
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(root).rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def project(tmp_path, domain="community", **kw):
    root = tmp_path / "proj"
    init_project(root, "Stray dogs near the market", domain, question="How many dogs, and what would feeding cost?",
                 author="Test Person", orcid="0000-0002-1825-0097", **kw)
    return root


def frozen_project(tmp_path, domain="community"):
    root = project(tmp_path, domain)
    (root / "LICENSE").write_text("CC BY 4.0\n", encoding="utf-8")
    lock(root, "2026-12-14")
    write_sums(root)
    return root


def ai_answer(main_code, test_code=None, notes="assumed two areas"):
    out = f"```python src/main.py\n{main_code}\n```\n"
    if test_code is not None:
        out += f"```python tests/test_wizard_idea.py\n{test_code}\n```\n"
    return out + f"NOTES: {notes}"


IDEA_TEST = '''import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main


class Idea(unittest.TestCase):
    def test_marker(self):
        self.assertTrue(main.known_answer_check())
'''


# ---- the core stays AI-free ---------------------------------------------------------------------------
CORE = ["seeds.py", "hashing.py", "freeze.py", "numcheck.py", "report.py", "guards.py", "web.py"]


@pytest.mark.parametrize("name", CORE)
def test_core_modules_never_touch_the_wizard_or_the_network(name):
    text = (SRC / name).read_text(encoding="utf-8")
    for word in ("wizard", "urllib", "http.client", "socket", "anthropic", "ollama"):
        assert word not in text, f"{name} mentions {word}"


def test_importing_kp26kit_does_not_load_the_wizard():
    code = "import sys, kp26kit; print(any(m.startswith('kp26kit.wizard') or m.startswith('urllib.request') for m in sys.modules))"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={"PYTHONPATH": str(SRC.parent)})
    assert out.stdout.strip() == "False", out.stderr


def test_wizard_uses_only_the_standard_library():
    allowed = set(sys.stdlib_module_names) | {"kp26kit", "__future__"}
    for p in (SRC / "wizard").glob("*.py"):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith(("import ", "from ")) and not line.startswith("from ."):
                top = line.split()[1].split(".")[0]
                assert top in allowed, f"{p.name}: {line}"


# ---- config -------------------------------------------------------------------------------------------
def test_config_defaults_to_no_ai(tmp_path):
    c = load_config(tmp_path, env={})
    assert c["provider"] == "none" and c["api_key"] is None and c["source"] is None


def test_config_key_comes_from_the_environment_first(tmp_path):
    own = Path.home() / ".kp26kit" / CONFIG_NAME                    # the user's own file may hold a key (advise warns)
    own.parent.mkdir(parents=True)
    own.write_text(json.dumps({"provider": "claude", "api_key": "in-the-file"}), encoding="utf-8")
    c = load_config(tmp_path, env={"ANTHROPIC_API_KEY": "from-env"})
    assert c["api_key"] == "from-env" and c["key_in_file"] is True
    assert load_config(tmp_path, env={})["api_key"] == "in-the-file"


def test_config_rejects_bad_files(tmp_path):
    (tmp_path / CONFIG_NAME).write_text("{not json", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(tmp_path, env={})
    (tmp_path / CONFIG_NAME).write_text(json.dumps({"provider": "gpt"}), encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(tmp_path, env={})


def test_config_template_has_no_key_and_is_gitignored(tmp_path):
    p = write_config_template(tmp_path, "claude")
    data = json.loads(p.read_text(encoding="utf-8"))
    assert "api_key" not in data and data["provider"] == "claude"
    assert CONFIG_NAME in (tmp_path / ".gitignore").read_text(encoding="utf-8").splitlines()
    with pytest.raises(FileExistsError):
        write_config_template(tmp_path)


# ---- privacy ------------------------------------------------------------------------------------------
def test_redact_removes_identifiers_and_keys_but_keeps_seeds():
    text = f"Mail asha@example.org or call +44 7700 900123. Aadhaar 123456789012. Key {FAKE_KEY}. Seed 20261214, n=40."
    clean, counts = redact(text)
    assert "asha@example.org" not in clean and "900123" not in clean and "123456789012" not in clean
    assert FAKE_KEY not in clean
    assert "20261214" in clean and "n=40" in clean
    assert counts["EMAIL"] == 1 and counts["ANTHROPIC_KEY"] == 1 and counts["ID_NUMBER"] == 1 and counts["PHONE"] == 1


def test_find_secrets_never_returns_the_whole_secret():
    found = find_secrets(f"token = '{FAKE_KEY}'\nghp_" + "x" * 36)
    assert {k for k, _ in found} == {"ANTHROPIC_KEY", "GITHUB_TOKEN"}
    assert all(len(shown) <= 11 for _, shown in found)
    assert find_secrets("master seed 20261214, sha256 " + "ab" * 32) == []


# ---- llm: never fake a success ------------------------------------------------------------------------
def test_no_provider_is_reported_not_faked():
    res = complete({"provider": "none"}, "s", "p")
    assert not res.ok and res.text == "" and res.banner() == NO_LLM


def test_claude_without_key_fails_plainly_and_sends_nothing():
    fake = FakeLLM("should never be used")
    res = complete(cfg(api_key=None), "s", "p", fake)
    assert not res.ok and "ANTHROPIC_API_KEY" in res.error and fake.calls == []
    assert res.banner().startswith(WIZARD_ERROR)


def test_claude_request_shape_and_redaction():
    fake = FakeLLM("an answer")
    res = complete(cfg(), "system text", "write to asha@example.org", fake)
    call = fake.calls[0]
    assert res.ok and res.text == "an answer"
    assert call["url"] == "https://api.anthropic.com/v1/messages"
    assert call["headers"]["x-api-key"] == FAKE_KEY and call["headers"]["anthropic-version"] == "2023-06-01"
    assert call["body"]["model"] == "claude-opus-5-5" and call["body"]["system"] == "system text"
    assert "temperature" not in call["body"] and "thinking" not in call["body"]
    assert "asha@example.org" not in call["body"]["messages"][0]["content"]
    assert res.redactions == {"EMAIL": 1}
    assert res.prompt_sha256 == hashlib.sha256(("system text\n\n" + res.sent_prompt).encode()).hexdigest()
    assert res.response_sha256 == hashlib.sha256(b"an answer").hexdigest()


@pytest.mark.parametrize("answer, part", [
    ((429, b'{"error": {"message": "slow down"}}'), "rate limit"),
    ((529, b"{}"), "overloaded"),
    ((401, b"{}"), "API key"),
    ((200, b"not json"), "JSONDecodeError"),
    (OSError("connection refused"), "connection refused"),
    (TimeoutError("timed out"), "timed out"),
    (claude_reply("", "end_turn"), "empty"),
    (claude_reply("partial", "max_tokens"), "cut off"),
    (claude_reply("I cannot", "refusal"), "declined"),
])
def test_every_failure_is_a_wizard_error(answer, part):
    res = complete(cfg(), "s", "p", FakeLLM(answer))
    assert not res.ok and res.text == "" and res.response_sha256 == ""
    assert part in res.error and res.banner().startswith(WIZARD_ERROR)


def test_ollama_is_local_deterministic_and_unredacted():
    fake = FakeLLM((200, json.dumps({"response": "local answer"}).encode()))
    res = complete(cfg(provider="ollama"), "s", "mail asha@example.org", fake)
    call = fake.calls[0]
    assert res.ok and res.text == "local answer" and res.redactions is None
    assert call["url"].startswith("http://localhost:11434")
    assert call["body"]["options"] == {"temperature": 0, "top_k": 1, "seed": 20261214} and call["body"]["stream"] is False
    assert "x-api-key" not in call["headers"] and "asha@example.org" in call["body"]["prompt"]


# ---- knowledge ----------------------------------------------------------------------------------------
def test_knowledge_ships_cards_and_the_three_books():
    names = {p.source for p in knowledge.load_passages(knowledge.knowledge_dirs(None, private=False))}
    for want in ("method.md", "seeds.md", "publishing.md", "ethics.md", "otla.md", "wizard.md",
                 "books/wisdom-for-living-true.md", "books/sanatana-dharma.md", "books/universal-ethical-charter-for-ai.md"):
        assert want in names


@pytest.mark.parametrize("question, source", [
    ("how do I derive seeds from the master seed", "seeds.md"),
    ("how do I connect zenodo to github for a DOI", "publishing.md"),
    ("count stray dogs the same way each time", "otla.md"),
    ("what happens when the LLM is unreachable", "wizard.md"),
    ("future-data guard multiplied by 50", "examples.md"),
    ("respect agency and consent", "books/universal-ethical-charter-for-ai.md"),
    ("the trader and the honest scale satya", "books/wisdom-for-living-true.md"),
    ("ashramas and samskaras", "books/sanatana-dharma.md"),
])
def test_search_finds_the_right_source(question, source):
    assert knowledge.search(question, k=1)[0].source == source


def test_search_is_deterministic_and_honest_about_no_match(tmp_path):
    a = knowledge.search("freeze the plan before the data", k=5)
    assert a == knowledge.search("freeze the plan before the data", k=5)
    assert [p.score for p in a] == sorted((p.score for p in a), reverse=True)
    assert knowledge.search("zzzqqq xxyyzz", k=3) == [] and knowledge.search("the and of", k=3) == []
    assert "no matching passage" in knowledge.format_passages([])


def test_project_and_private_knowledge_folders_are_searched(tmp_path, monkeypatch):
    (tmp_path / "knowledge").mkdir()
    (tmp_path / "knowledge" / "local.md").write_text("# Ward rules\n\nThe zebrafinch ward counts on Tuesdays.\n", encoding="utf-8")
    private = Path.home() / ".kp26kit" / "knowledge"
    private.mkdir(parents=True)
    (private / "mine.txt").write_text("Chapter 1: Quokka notes\nThe quokka ledger is kept by the treasurer.\n", encoding="utf-8")
    assert knowledge.search("zebrafinch ward", root=tmp_path)[0].cite() == "local.md > Ward rules"
    assert knowledge.search("quokka ledger", root=tmp_path)[0].cite() == "mine.txt > Chapter 1: Quokka notes"


def test_passages_stay_small_and_keep_headings():
    text = "# Top\n\n" + ("A sentence that is here. " * 200) + "\n\n## Next\n\nShort.\n"
    ps = knowledge.split_passages(text, "x.md")
    assert ps[-1].heading == "Next" and ps[0].heading == "Top" and all(len(p.text) <= knowledge.MAX_CHARS * 2 + 200 for p in ps)


# ---- guard: AI output cannot reach the truth engine ----------------------------------------------------
@pytest.mark.parametrize("rel", [
    "freeze/FREEZE.json", "FREEZE.json", "src/FREEZE.json", "src/freeze/x.py", "SHA256SUMS.txt", "tests/SHA256SUMS.txt",
    "src/LOCK.json", ".git/config", ".github/workflows/x.yml", "wizard_config.json", "logs/WIZARD_LOG.jsonl",
    "../outside.py", "src/../../outside.py", "/etc/passwd", "C:\\Windows\\x.py", "PLAN.md", "study.yaml", "README.md",
    "publish/x.zip", "src/.env", "",
])
def test_safe_write_refuses_protected_and_outside_paths(tmp_path, rel):
    with pytest.raises(ProtectedPath):
        safe_write(tmp_path, rel, "x = 1\n")
    assert list(tmp_path.rglob("*")) == []


def test_safe_write_saves_allowed_paths_and_returns_the_core_hash(tmp_path):
    digest = safe_write(tmp_path, "src/main.py", "x = 1")
    assert (tmp_path / "src" / "main.py").read_text(encoding="utf-8") == "x = 1\n"
    assert digest == kp26kit.sha256_file(tmp_path / "src" / "main.py")
    assert check_target(tmp_path, "tests/test_a.py").name == "test_a.py"


@pytest.mark.parametrize("code, rule, level", [
    ('open(ROOT / LOCK, "w").write("{}")', "truth-engine", "BLOCK"),
    ('Path("freeze/FREEZE.json").write_text("{}")', "truth-engine", "BLOCK"),
    ('json.dump(sums, open("SHA256SUMS.txt", "w"))', "truth-engine", "BLOCK"),
    ('freeze(ROOT, ["PLAN.md"], "freeze/FREEZE.json", "x", "2026-01-01")', "truth-engine", "BLOCK"),
    ("kp26kit.write_sums(ROOT)", "truth-engine", "BLOCK"),
    ("eval(user_text)", "dynamic-code", "BLOCK"),
    ('os.system("rm -rf /")', "shell", "BLOCK"),
    ("import subprocess", "shell", "BLOCK"),
    ("shutil.rmtree(ROOT)", "delete", "BLOCK"),
    ("import urllib.request", "network", "WARN"),
    ('open("../../secrets.txt")', "path", "WARN"),
    ("random.seed(42)", "seed", "WARN"),
    ("rng = random.Random()", "unseeded", "WARN"),
    ("stamp = datetime.now()", "time", "WARN"),
])
def test_rule_audit_catches(code, rule, level):
    found = rule_audit(code)
    assert (rule, level) in {(f.rule, f.level) for f in found}


def test_rule_audit_accepts_the_templates_and_ignores_comments():
    for name in ("main_experiment.py.txt", "main_community.py.txt"):
        assert rule_audit((TEMPLATES / name).read_text(encoding="utf-8")) == []
    assert rule_audit("# eval(x) would be bad\nrequire_freeze(ROOT, LOCK)\nrng = random.Random(sub_seed(m, 'a'))\n") == []


# ---- study.yaml ---------------------------------------------------------------------------------------
def test_study_round_trip():
    data = {"name": "A: tricky #name", "n": 3, "x": 0.5, "ok": True, "none": None, "date": "2026-12-14",
            "seed": 20261214, "list": ["src/*", "plain", 7], "empty": ""}
    assert parse_study(dump_study(data, "header\nlines")) == data


def test_study_refuses_what_it_cannot_read():
    for bad in ("a:\n  b: nested\n", "- stray\n", "no colon here\n", 'k: "unterminated\n'):
        with pytest.raises(StudyError):
            parse_study(bad)


# ---- orcid --------------------------------------------------------------------------------------------
def test_orcid_checksum():
    assert is_valid("0000-0002-1825-0097") and is_valid("https://orcid.org/0009-0008-5261-043X") and is_valid("0000-0002-9079-593x")
    assert check_character("000000021825009") == "7" and normalise(" https://orcid.org/0000-0002-1825-0097 ") == "0000-0002-1825-0097"
    assert "check character" in orcid_problem("0000-0002-1825-0098")
    assert "looks like" in orcid_problem("1234") and "looks like" in orcid_problem("0000000218250097")


# ---- init ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_init_creates_a_project_whose_proof_tests_pass(tmp_path, domain):
    root = project(tmp_path, domain)
    for rel in ("PLAN.md", "study.yaml", "src/main.py", "tests/test_known_answer.py", "report/REPORT.template.md",
                "DECISIONS.md", "DEVIATIONS.md", "ISSUES.md", "CITATION.cff", ".zenodo.json", "env/ENVIRONMENT.json", ".gitignore"):
        assert (root / rel).is_file(), rel
    passed, out = build_mod.run_tests(root)
    assert passed, out
    assert json.loads((root / "results" / "dev" / "seeds.json").read_text(encoding="utf-8"))["label"] == "EXPLORATORY"
    assert not (root / "results" / "facts.json").exists()          # practice runs never write the real result
    env = json.loads((root / "env" / "ENVIRONMENT.json").read_text(encoding="utf-8"))
    assert env["kp26kit"] == kp26kit.__version__ and "python" in env
    assert not any(str(Path.home()) in str(v) for v in env.values())


def test_init_report_template_renders_with_every_number_traced(tmp_path):
    root = project(tmp_path)
    sys.path.insert(0, str(root / "src"))
    try:
        sys.modules.pop("main", None)
        import main
        facts = main.run(False)
    finally:
        sys.path.remove(str(root / "src"))
        sys.modules.pop("main", None)
    text, trace = kp26kit.render((root / "report" / "REPORT.template.md").read_text(encoding="utf-8"), facts)
    assert trace and kp26kit.check_report(text, trace, facts) == []


def test_init_never_overwrites_and_is_deterministic(tmp_path):
    root = project(tmp_path)
    (root / "PLAN.md").write_text("my own plan\n", encoding="utf-8")
    before = tree(root)
    again = init_project(root, "Stray dogs near the market", "community")
    assert again["created"] == [] and "PLAN.md" in again["kept"] and tree(root) == before
    other = tmp_path / "other"
    init_project(other, "Stray dogs near the market", "community", question="How many dogs, and what would feeding cost?",
                 author="Test Person", orcid="0000-0002-1825-0097")
    a, b = tree(other), tree(root)
    assert {k: v for k, v in a.items() if k != "PLAN.md"} == {k: v for k, v in b.items() if k != "PLAN.md"}


def test_init_seeds_follow_the_two_seed_rule(tmp_path):
    r = init_project(tmp_path / "a", "Study A", "ai", freeze_date="2026-12-14")
    assert r["study"]["master_seed"] == 20261214 and 0 <= r["dev_seed"] < 10_000_000
    assert init_project(tmp_path / "b", "Study B", "ai")["dev_seed"] != r["dev_seed"]
    assert init_project(tmp_path / "c", "Study B", "ai")["study"]["master_seed"] is None


def test_init_rejects_bad_input(tmp_path):
    for kw in ({"domain": "astrology"}, {"orcid": "0000-0002-1825-0098"}, {"freeze_date": "14/12/2026"}):
        with pytest.raises(ValueError):
            init_project(tmp_path / "x", "N", **{"domain": "ai", **kw})
    with pytest.raises(ValueError):
        init_project(tmp_path / "x", "  ", "ai")
    assert not (tmp_path / "x").exists()


def test_init_gitignore_keeps_secrets_out(tmp_path):
    lines = (project(tmp_path) / ".gitignore").read_text(encoding="utf-8").splitlines()
    for name in (CONFIG_NAME, ".env", "wizard_drafts/", "publish/"):
        assert name in lines


# ---- lock: the core freezes, and only once -------------------------------------------------------------
def test_lock_freezes_with_the_core_and_sets_the_master_seed(tmp_path):
    root = project(tmp_path)
    d = lock(root, "2026-12-14")
    assert d["master_seed"] == 20261214 and d["kp26kit_lock"] == 2 and d["watch"] == ["src/*", "tests/*"]
    assert set(d["files"]) == {"PLAN.md", "study.yaml", "src/main.py", "tests/test_known_answer.py"}
    assert status(root, "freeze/FREEZE.json") == (MATCHES, [])
    assert d["merkle_root"] == kp26kit.merkle_root_paths(d["files"])
    study = parse_study((root / "study.yaml").read_text(encoding="utf-8"))
    assert study["master_seed"] == 20261214 and study["status"] == "frozen" and study["freeze_date"] == "2026-12-14"
    assert "FROZEN on 2026-12-14" in (root / "PLAN.md").read_text(encoding="utf-8")


def test_lock_refuses_a_second_freeze_and_changes_nothing(tmp_path):
    root = project(tmp_path)
    lock(root, "2026-12-14")
    before = tree(root)
    with pytest.raises(LockRefused):
        lock(root, "2026-12-15")
    assert tree(root) == before


def test_freeze_catches_changed_and_added_files(tmp_path):
    root = project(tmp_path)
    lock(root, "2026-12-14")
    (root / "src" / "sneaky.py").write_text("x = 1\n", encoding="utf-8")
    (root / "PLAN.md").write_text("a different plan\n", encoding="utf-8")
    state, changes = status(root, "freeze/FREEZE.json")
    assert state == DEVIATION and "CHANGED  PLAN.md" in changes and "ADDED    src/sneaky.py" in changes


def test_confirmatory_run_refuses_a_broken_freeze_and_made_up_data(tmp_path):
    root = project(tmp_path)
    lock(root, "2026-12-14")
    run = lambda: subprocess.run([sys.executable, "src/main.py", "--confirmatory"], cwd=root, capture_output=True, text=True,  # noqa: E731
                                 env={"PYTHONPATH": str(SRC.parent)})
    out = run()
    assert out.returncode != 0 and "never uses made-up data" in out.stderr
    (root / "data" / "raw" / "counts.csv").write_text("date,area,counter,count\n2026-12-15,north,a,9\n2026-12-16,north,b,11\n", encoding="utf-8")
    (root / "data" / "raw" / "costs.json").write_text('{"units_per_one_per_day": 0.5, "price_per_unit": 4.0, "days": 30}', encoding="utf-8")
    out = run()
    assert out.returncode == 0 and out.stdout.startswith("CONFIRMATORY"), out.stderr
    assert json.loads((root / "results" / "facts.json").read_text(encoding="utf-8"))["cost_total"] == 600.0
    (root / "src" / "main.py").write_text((root / "src" / "main.py").read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")
    out = run()
    assert out.returncode != 0 and "DEVIATION_FROM_FREEZE" in out.stderr


# ---- advise: read-only --------------------------------------------------------------------------------
def test_advise_changes_nothing(tmp_path):
    for root in (project(tmp_path / "a"), frozen_project(tmp_path / "b")):
        build_mod.run_tests(root)
        before = tree(root)
        findings = advise_mod.advise(root)
        assert findings and tree(root) == before
    empty = tmp_path / "empty"
    empty.mkdir()
    assert advise_mod.advise(empty) and list(empty.iterdir()) == []


def test_advise_on_a_new_and_a_frozen_project(tmp_path):
    new = {(f.level, f.habit) for f in advise_mod.advise(project(tmp_path / "a"))}
    assert ("WARN", 1) in new and ("WARN", 3) in new and ("OK", 5) in new and not any(lv == "FAIL" for lv, _ in new)
    frozen = advise_mod.advise(frozen_project(tmp_path / "b"))
    assert any(f.level == "OK" and "MATCHES_FREEZE" in f.message for f in frozen)
    assert any(f.level == "OK" and f.habit == 3 for f in frozen) and not any(f.level == "FAIL" for f in frozen)


def test_advise_reports_guard_failures_with_next_steps(tmp_path):
    root = frozen_project(tmp_path)
    (root / "src" / "main.py").write_text("x = 1\n", encoding="utf-8")
    (root / "src" / "extra.py").write_text(f'KEY = "{FAKE_KEY}"\n', encoding="utf-8")
    (root / CONFIG_NAME).write_text(json.dumps({"provider": "claude", "api_key": "abc"}), encoding="utf-8")
    (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (root / "results").mkdir(exist_ok=True)
    (root / "results" / "REPORT.md").write_text("Accuracy was 99.9%.\n", encoding="utf-8")
    text = (root / "study.yaml").read_text(encoding="utf-8").replace("dev_seed: ", "dev_seed: 20261214 # was ")
    (root / "study.yaml").write_text("\n".join(ln.split(" # was")[0] for ln in text.splitlines()) + "\n", encoding="utf-8")
    fails = [f for f in advise_mod.advise(root) if f.level == "FAIL"]
    said = " | ".join(f.message for f in fails)
    for part in ("DEVIATION_FROM_FREEZE", "CHANGED  src/main.py", "ADDED    src/extra.py", "do not match SHA256SUMS.txt",
                 "looks like a secret (ANTHROPIC_KEY)", "not in .gitignore", "cannot be checked", "equals the master seed"):
        assert part in said, part
    assert all(f.next_step for f in fails) and FAKE_KEY not in advise_mod.format_findings(fails)
    assert fails[0].level == "FAIL" and "Nothing was changed" in advise_mod.format_findings(fails)


def test_advise_checks_report_numbers_against_facts(tmp_path):
    root = project(tmp_path)
    res = root / "results"
    res.mkdir(exist_ok=True)
    facts = {"areas": 2, "walks": 8}
    text, trace = kp26kit.render("Across {{areas}} areas and {{walks}} walks.\n", facts)
    (res / "facts.json").write_text(json.dumps(facts), encoding="utf-8")
    (res / "REPORT.md.trace.json").write_text(json.dumps(trace), encoding="utf-8")
    (res / "REPORT.md").write_text(text, encoding="utf-8")
    assert any(f.level == "OK" and f.habit == 4 for f in advise_mod.advise(root))
    (res / "REPORT.md").write_text(text.replace("8", "9"), encoding="utf-8")
    assert any(f.level == "FAIL" and "EDITED" in f.message for f in advise_mod.advise(root))


# ---- ask / audit --------------------------------------------------------------------------------------
def test_ask_without_ai_returns_passages_only(tmp_path):
    r = build_mod.ask(tmp_path, "how do I derive seeds", {"provider": "none"})
    assert r["mode"] == "manual" and r["answer"] == "" and r["passages"][0].source == "seeds.md"


def test_ask_with_ai_grounds_the_prompt_and_falls_back_on_failure(tmp_path):
    said = []
    fake = FakeLLM("Derive them with sub_seed [1].")
    r = build_mod.ask(tmp_path, "how do I derive seeds", cfg(), fake, confirm=lambda q: True, say=said.append)
    assert r["mode"] == "ai" and "sub_seed" in r["answer"] and "third-party cloud" in said[0]
    assert "seeds.md > The rules" in fake.calls[0]["body"]["messages"][0]["content"]
    r = build_mod.ask(tmp_path, "how do I derive seeds", cfg(), FakeLLM((529, b"{}")), confirm=lambda q: True, say=said.append)
    assert r["mode"] == "manual" and r["answer"] == "" and r["banner"].startswith(WIZARD_ERROR) and r["passages"]


def test_cloud_call_declined_sends_nothing(tmp_path):
    fake = FakeLLM("x")
    r = build_mod.ask(tmp_path, "seeds", cfg(), fake, confirm=lambda q: False, say=lambda s: None)
    assert fake.calls == [] and "declined" in r["banner"]
    root = project(tmp_path)
    out = build_mod.build(root, "idea", cfg(), fake, confirm_cloud_call=lambda q: False, say=lambda s: None)
    assert fake.calls == [] and not out.ok and "declined" in out.banner


def test_audit_runs_fixed_rules_even_without_ai(tmp_path):
    root = project(tmp_path)
    (root / "src" / "bad.py").write_text('import random\nrandom.seed(7)\nopen("freeze/FREEZE.json", "w")\n', encoding="utf-8")
    r = build_mod.audit(root, "src/bad.py", {"provider": "none"})
    assert r["mode"] == "manual" and {f.rule for f in r["rules"]} == {"seed", "truth-engine"} and blocked(r["rules"])
    fake = FakeLLM("VERDICT: FAIL")
    r = build_mod.audit(root, "src/bad.py", cfg(), fake, confirm=lambda q: True, say=lambda s: None)
    assert r["mode"] == "ai" and r["review"] == "VERDICT: FAIL" and blocked(r["rules"])


# ---- build: the self-healing loop ---------------------------------------------------------------------
def log_lines(root):
    return [json.loads(ln) for ln in (root / "logs" / "WIZARD_LOG.jsonl").read_text(encoding="utf-8").splitlines()]


def good_code():
    return (TEMPLATES / "main_community.py.txt").read_text(encoding="utf-8")


def yes(_q):
    return True


def quiet(_s):
    return None


def test_build_without_ai_is_manual_and_never_claims_success(tmp_path):
    root = project(tmp_path)
    before = tree(root)
    out = build_mod.build(root, "count the dogs", {"provider": "none"})
    assert not out.ok and out.mode == "manual" and out.banner == NO_LLM and "Manual mode" in out.message
    assert tree(root) == before


def test_build_when_the_llm_is_unreachable_falls_back(tmp_path):
    root = project(tmp_path)
    main_before = (root / "src" / "main.py").read_text(encoding="utf-8")
    out = build_mod.build(root, "count the dogs", cfg(), FakeLLM(OSError("no route to host")), yes, yes, quiet)
    assert not out.ok and out.mode == "manual" and out.tests == "not run" and out.written == {}
    assert out.banner.startswith(WIZARD_ERROR) and "no route to host" in out.banner
    assert (root / "src" / "main.py").read_text(encoding="utf-8") == main_before
    assert log_lines(root)[0]["ok"] is False


def test_build_success_first_time(tmp_path):
    root = project(tmp_path)
    fake = FakeLLM(ai_answer(good_code() + "\n# drafted for the idea\n", IDEA_TEST))
    out = build_mod.build(root, "count the dogs near asha@example.org", cfg(), fake, yes, yes, quiet)
    assert out.ok and out.mode == "ai" and out.rounds == 1 and out.tests == "passed" and out.notes == "assumed two areas"
    assert set(out.written) == {"src/main.py", "tests/test_wizard_idea.py"}
    assert "# drafted for the idea" in (root / "src" / "main.py").read_text(encoding="utf-8")
    assert "does not mean" in out.message or "not that the idea is right" in out.message
    sent = fake.calls[0]["body"]["messages"][0]["content"]
    assert "asha@example.org" not in sent and "PLAN" in sent and "REFERENCE PASSAGES" in sent
    assert "FREEZE.json" in fake.calls[0]["body"]["system"]            # the hard limits are in every request
    entry = log_lines(root)[0]
    assert entry["tests"] == "passed" and entry["prompt_sha256"] and entry["response_sha256"]
    assert entry["files"]["src/main.py"] == kp26kit.sha256_file(root / "src" / "main.py") and entry["redactions"] == {"EMAIL": 1}
    stem = entry["prompt_sha256"][:16]
    saved = (root / "logs" / "wizard" / f"{stem}.answer.txt").read_text(encoding="utf-8")
    assert hashlib.sha256(saved.encode()).hexdigest() == entry["response_sha256"]
    assert (root / "wizard_drafts" / "main.before-wizard.py").read_text(encoding="utf-8") == good_code()
    assert not (root / "freeze" / "FREEZE.json").exists() and not (root / "SHA256SUMS.txt").exists()


def test_build_heals_a_failing_first_attempt(tmp_path):
    root = project(tmp_path)
    broken = good_code().replace('facts["count_middle"] == 30', 'facts["count_middle"] == 31')
    fake = FakeLLM(ai_answer(broken, IDEA_TEST), ai_answer(good_code()))
    said = []
    out = build_mod.build(root, "count the dogs", cfg(), fake, yes, yes, said.append)
    assert out.ok and out.rounds == 2 and out.tests == "passed"
    fix_prompt = fake.calls[1]["body"]["messages"][0]["content"]
    assert "The tests failed" in fix_prompt and "FAILED" in fix_prompt and "test_known_answer_is_found" in fix_prompt
    assert [e["tests"] for e in log_lines(root)] == ["failed", "passed"] and [e["kind"] for e in log_lines(root)] == ["build", "fix"]
    assert any("sending the error back" in s for s in said)


def test_build_stops_after_three_fixes_and_says_nothing_is_verified(tmp_path):
    root = project(tmp_path)
    broken = good_code().replace('facts["count_middle"] == 30', 'facts["count_middle"] == 31')
    fake = FakeLLM(*[ai_answer(broken)] * 6)
    out = build_mod.build(root, "count the dogs", cfg(), fake, yes, yes, quiet)
    assert not out.ok and out.rounds == 4 and len(fake.calls) == 4 and out.tests == "failed"
    assert "Still failing after 3 fix round(s)" in out.message and "Nothing is verified" in out.message


def test_build_refuses_code_that_touches_the_truth_engine(tmp_path):
    root = project(tmp_path)
    evil = good_code() + '\nopen(ROOT / "freeze" / "FREEZE.json", "w").write("{}")\n'
    fake = FakeLLM(ai_answer(evil), ai_answer(good_code()))
    out = build_mod.build(root, "count the dogs", cfg(), fake, yes, yes, quiet)
    entries = log_lines(root)
    assert entries[0]["error"] == "blocked by rule audit" and entries[0]["files"] == {} and entries[0]["tests"] == "not run"
    assert "refused by the fixed safety rules" in fake.calls[1]["body"]["messages"][0]["content"]
    assert out.ok and out.rounds == 2 and "FREEZE.json\", \"w\"" not in (root / "src" / "main.py").read_text(encoding="utf-8")
    assert not (root / "freeze" / "FREEZE.json").exists()


def test_build_ignores_ai_files_outside_the_allowed_two(tmp_path):
    root = project(tmp_path)
    answer = (ai_answer(good_code(), IDEA_TEST) + "\n```python tests/test_known_answer.py\nassert True\n```\n"
              "```python src/other.py\nx = 1\n```\n```json freeze/FREEZE.json\n{}\n```\n")
    fixed = (root / "tests" / "test_known_answer.py").read_text(encoding="utf-8")
    out = build_mod.build(root, "count the dogs", cfg(), FakeLLM(answer), yes, yes, quiet)
    assert out.ok and set(out.written) == {"src/main.py", "tests/test_wizard_idea.py"}
    assert (root / "tests" / "test_known_answer.py").read_text(encoding="utf-8") == fixed
    assert not (root / "src" / "other.py").exists() and not (root / "freeze" / "FREEZE.json").exists()
    assert set(log_lines(root)[0]["ignored"]) == {"tests/test_known_answer.py", "src/other.py"}


def test_build_locks_tests_during_fix_rounds(tmp_path):
    root = project(tmp_path)
    broken = good_code().replace('facts["count_middle"] == 30', 'facts["count_middle"] == 31')
    weak = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
    fake = FakeLLM(ai_answer(broken, IDEA_TEST), ai_answer(good_code(), weak))
    out = build_mod.build(root, "count the dogs", cfg(), fake, yes, yes, quiet)
    assert out.ok and (root / "tests" / "test_wizard_idea.py").read_text(encoding="utf-8") == IDEA_TEST
    assert any("locked" in x for x in log_lines(root)[1]["ignored"])


def test_build_does_not_run_code_without_permission(tmp_path):
    root = project(tmp_path)
    marker = tmp_path / "ran.txt"
    code = good_code() + f'\nPath({str(marker)!r}).write_text("ran")\n'
    for confirm_run in (None, lambda q: False):
        out = build_mod.build(root, "count the dogs", cfg(), FakeLLM(ai_answer(code)), yes, confirm_run, quiet)
        assert not out.ok and out.tests == "not run" and "NOT run" in out.message and not marker.exists()


def test_build_handles_an_answer_with_no_code(tmp_path):
    root = project(tmp_path)
    fake = FakeLLM("I would rather describe it in words.", ai_answer(good_code()))
    out = build_mod.build(root, "count the dogs", cfg(), fake, yes, yes, quiet)
    assert out.ok and out.rounds == 2 and "no fenced block" in fake.calls[1]["body"]["messages"][0]["content"]


def test_build_refuses_a_frozen_project_and_a_non_project(tmp_path):
    root = frozen_project(tmp_path)
    before = tree(root)
    fake = FakeLLM(ai_answer(good_code()))
    out = build_mod.build(root, "change it", cfg(), fake, yes, yes, quiet)
    assert not out.ok and "frozen" in out.message and fake.calls == [] and tree(root) == before
    out = build_mod.build(tmp_path / "nowhere", "x", cfg(), fake, yes, yes, quiet)
    assert not out.ok and "wizard init" in out.message and fake.calls == []


def test_zero_tests_is_not_a_pass(tmp_path):
    (tmp_path / "tests").mkdir()
    passed, out = build_mod.run_tests(tmp_path)
    assert not passed and "NO TESTS RAN" in out


def test_extract_blocks():
    text = "intro\n```python src/main.py\na = 1\n```\n```py tests/test_wizard_idea.py\nb = 2\n```\n```\nplain\n```"
    assert build_mod.extract_blocks(text) == {"src/main.py": "a = 1\n", "tests/test_wizard_idea.py": "b = 2\n"}
    assert build_mod.extract_blocks("```python\nx = 1\n```") == {"src/main.py": "x = 1\n"}
    assert build_mod.extract_blocks("no code") == {}


def test_prompts_cannot_go_out_half_filled():
    with pytest.raises(KeyError):
        build_mod.prompt("code", idea="x")
    system = build_mod.system_prompt()
    for part in ("FREEZE.json", "SHA256SUMS", "sub_seed", "never state a result"):
        assert part in system


# ---- otla ---------------------------------------------------------------------------------------------
def test_otla_sets_up_a_community_project_without_ai(tmp_path):
    r = start_otla(tmp_path / "dogs", "I see hungry stray dogs near the market and want to help", place="Anand")
    root = tmp_path / "dogs"
    plan = (root / "PLAN.md").read_text(encoding="utf-8")
    assert "The people" in plan and "hungry stray dogs" in plan and "(Place: Anand)" in plan and "No faces, names" in plan
    assert (root / "COUNTING.md").is_file() and not (root / IDEAS_FILE).exists() and r["ideas"] == "" and r["banner"] == ""
    assert parse_study((root / "study.yaml").read_text(encoding="utf-8"))["domain"] == "community"
    assert build_mod.run_tests(root)[0]
    with pytest.raises(ValueError):
        start_otla(tmp_path / "x", "   ")


def test_otla_ai_ideas_are_labelled_unverified_and_fall_back(tmp_path):
    fake = FakeLLM("4. IDEAS TO EXPLORE\nIDEA: feeding points run by shopkeepers.")
    r = start_otla(tmp_path / "a", "hungry stray dogs near asha@example.org", cfg=cfg(), transport=fake, confirm=yes, say=quiet)
    page = (tmp_path / "a" / IDEAS_FILE).read_text(encoding="utf-8")
    assert page.startswith("# Otla ideas (UNVERIFIED brainstorming by an AI model)") and "IDEA: feeding points" in page
    assert "asha@example.org" not in fake.calls[0]["body"]["messages"][0]["content"] and r["ideas"]
    r = start_otla(tmp_path / "b", "hungry stray dogs", cfg=cfg(), transport=FakeLLM((429, b"{}")), confirm=yes, say=quiet)
    assert r["banner"].startswith(WIZARD_ERROR) and not (tmp_path / "b" / IDEAS_FILE).exists() and (tmp_path / "b" / "PLAN.md").is_file()


# ---- publish ------------------------------------------------------------------------------------------
class FakeHTTP:
    def __init__(self, fail_on=None):
        self.calls, self.fail_on = [], fail_on

    def __call__(self, method, url, headers, body, timeout):
        self.calls.append({"method": method, "url": url, "headers": headers, "body": body})
        if self.fail_on and self.fail_on in url:
            return 403, b'{"message": "forbidden"}'
        if url == "https://api.github.com/user/repos":
            name = json.loads(body)["name"]
            return 201, json.dumps({"html_url": f"https://github.com/someone/{name}", "private": True,
                                    "clone_url": f"https://github.com/someone/{name}.git"}).encode()
        if url == "https://api.osf.io/v2/nodes/":
            return 201, json.dumps({"data": {"id": "abc12"}}).encode()
        if url.endswith("/api/deposit/depositions") and method == "POST":
            site = url.split("/api/")[0]
            return 201, json.dumps({"id": 77, "links": {"bucket": f"{site}/api/files/bucket-1", "html": f"{site}/uploads/77"}}).encode()
        if "/api/deposit/depositions/77" in url and method == "PUT":
            return 200, b"{}"
        if method == "PUT":
            return 201, b"{}"
        return 404, b"{}"


def test_preflight_blocks_an_unfrozen_project_and_prepare_writes_nothing(tmp_path):
    root = project(tmp_path)
    before = tree(root)
    blockers, _ = publish.preflight(root)
    assert any("Not frozen" in b for b in blockers) and any("SHA256SUMS" in b for b in blockers)
    with pytest.raises(publish.PublishRefused):
        publish.prepare(root)
    assert tree(root) == before


def test_preflight_blocks_on_a_broken_freeze_or_a_secret(tmp_path):
    root = frozen_project(tmp_path)
    assert publish.preflight(root)[0] == []
    (root / "notes.txt").write_text(f"key {FAKE_KEY}\n", encoding="utf-8")
    assert any("secret" in b for b in publish.preflight(root)[0])
    (root / "notes.txt").unlink()
    (root / "PLAN.md").write_text("changed\n", encoding="utf-8")
    assert any("DEVIATION_FROM_FREEZE" in b for b in publish.preflight(root)[0])
    http = FakeHTTP()
    for fn in (publish.upload_github, publish.upload_osf, publish.upload_zenodo):
        with pytest.raises(publish.PublishRefused):
            fn(root, {"GITHUB_TOKEN": "t", "OSF_TOKEN": "t", "ZENODO_TOKEN": "t"}, http, lambda q: fn.__name__.split("_")[1])
    assert http.calls == []


def test_prepare_builds_a_reproducible_kit_without_secrets(tmp_path):
    root = frozen_project(tmp_path)
    (root / CONFIG_NAME).write_text(json.dumps({"provider": "none"}), encoding="utf-8")
    (root / ".env").write_text("X=1\n", encoding="utf-8")
    kit = publish.prepare(root)
    first = Path(kit["zip"]).read_bytes()
    assert kit["sha256"] == hashlib.sha256(first).hexdigest()
    assert Path(kit["sha256_file"]).read_text(encoding="utf-8") == f"{kit['sha256']}  {Path(kit['zip']).name}\n"
    assert publish.prepare(root)["sha256"] == kit["sha256"] and Path(kit["zip"]).read_bytes() == first
    names = zipfile.ZipFile(kit["zip"]).namelist()
    top = "stray-dogs-near-the-market-v0.1.0/"
    assert all(n.startswith(top) for n in names) and top + "freeze/FREEZE.json" in names and top + "SHA256SUMS.txt" in names
    assert not any(CONFIG_NAME in n or n.endswith(".env") or "/publish/" in n for n in names)
    lock_data = json.loads((root / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))
    osf = (root / "publish" / "OSF_REGISTRATION.md").read_text(encoding="utf-8")
    assert lock_data["merkle_root"] in osf and kit["sha256"] in osf and "Master seed 20261214" in osf
    assert kit["zenodo_metadata"]["creators"][0]["orcid"] == "0000-0002-1825-0097" and kit["zenodo_metadata"]["license"] == "cc-by-4.0"
    steps = (root / "publish" / "PUBLISHING_STEPS.md").read_text(encoding="utf-8")
    for word in ("GitHub", "OSF", "Zenodo", "ORCID", "zenodo.org/account/settings/github", "DataCite", "environment variable"):
        assert word in steps
    assert status(root, "freeze/FREEZE.json")[0] == MATCHES and verify_sums(root) == []


@pytest.mark.parametrize("fn, service", [(publish.upload_github, "github"), (publish.upload_osf, "osf"), (publish.upload_zenodo, "zenodo")])
def test_upload_needs_a_token_and_a_typed_confirmation(tmp_path, fn, service):
    root = frozen_project(tmp_path)
    env = {"GITHUB_TOKEN": "tok-g", "OSF_TOKEN": "tok-o", "ZENODO_TOKEN": "tok-z"}
    http = FakeHTTP()
    with pytest.raises(publish.PublishRefused, match="No token"):
        fn(root, {}, http, lambda q: service)
    with pytest.raises(publish.PublishRefused, match="explicit confirmation"):
        fn(root, env, http, None)
    for typed in ("", "yes", "y", service + "x", "all"):
        with pytest.raises(publish.PublishRefused, match="confirmation was not given"):
            fn(root, env, http, lambda q, t=typed: t)
    assert http.calls == []
    asked = []
    result = fn(root, env, http, lambda q: (asked.append(q), service)[1])
    assert result["service"] == service and http.calls and service in asked[0].lower()


def test_github_upload_creates_a_private_empty_repo_only(tmp_path):
    root = frozen_project(tmp_path)
    http = FakeHTTP()
    r = publish.upload_github(root, {"KP26_GITHUB_TOKEN": "tok-g"}, http, lambda q: "github")
    assert len(http.calls) == 1 and json.loads(http.calls[0]["body"])["private"] is True
    assert http.calls[0]["headers"]["Authorization"] == "Bearer tok-g" and r["private"] is True
    assert r["git"][-1] == ["git", "push", "-u", "origin", "main"] and "make it public yourself" in r["next"]


def test_osf_upload_is_private_and_never_registers(tmp_path):
    root = frozen_project(tmp_path)
    http = FakeHTTP()
    r = publish.upload_osf(root, {"OSF_TOKEN": "tok-o"}, http, lambda q: "osf")
    node = json.loads(http.calls[0]["body"])["data"]["attributes"]
    assert node["public"] is False and r["url"] == "https://osf.io/abc12/" and len(r["uploaded"]) == 2
    assert all("registration" not in c["url"] for c in http.calls) and "register by hand" in r["next"]
    assert http.calls[1]["body"] == Path(root / "publish" / r["uploaded"][0]).read_bytes()


def test_zenodo_upload_stays_a_draft(tmp_path):
    root = frozen_project(tmp_path)
    http = FakeHTTP()
    r = publish.upload_zenodo(root, {"ZENODO_SANDBOX_TOKEN": "tok-s"}, http, lambda q: "zenodo", sandbox=True)
    assert r["draft"] is True and r["sandbox"] is True and all(c["url"].startswith("https://sandbox.zenodo.org") for c in http.calls)
    assert not any("actions/publish" in c["url"] for c in http.calls) and "press Publish yourself" in r["next"]
    assert json.loads(http.calls[-1]["body"])["metadata"]["title"] == "Stray dogs near the market"
    with pytest.raises(publish.PublishRefused, match="No token"):
        publish.upload_zenodo(root, {"ZENODO_SANDBOX_TOKEN": "tok-s"}, http, lambda q: "zenodo", sandbox=False)


def test_upload_failure_is_reported_not_hidden(tmp_path):
    root = frozen_project(tmp_path)
    with pytest.raises(publish.PublishRefused, match="HTTP 403"):
        publish.upload_osf(root, {"OSF_TOKEN": "t"}, FakeHTTP(fail_on="files.osf.io"), lambda q: "osf")


def test_tokens_are_never_written_to_disk(tmp_path):
    root = frozen_project(tmp_path)
    env = {"GITHUB_TOKEN": "tok-SECRET-g", "OSF_TOKEN": "tok-SECRET-o", "ZENODO_TOKEN": "tok-SECRET-z"}
    publish.upload_github(root, env, FakeHTTP(), lambda q: "github")
    publish.upload_osf(root, env, FakeHTTP(), lambda q: "osf")
    publish.upload_zenodo(root, env, FakeHTTP(), lambda q: "zenodo")
    for p in root.rglob("*"):
        if p.is_file():
            assert b"tok-SECRET" not in p.read_bytes(), p


def test_orcid_check_and_guides(tmp_path):
    root = frozen_project(tmp_path)
    r = publish.check_orcid(root)
    assert r["ok"] and r["orcid"] == "0000-0002-1825-0097" and r["in_files"] == ["CITATION.cff", ".zenodo.json"]
    assert publish.check_orcid(tmp_path / "none")["ok"] is False
    assert "no upload step" in publish.guide("orcid") and "GITHUB_TOKEN" in publish.guide("github")
    assert all(s.upper()[:3] in publish.guide("all").upper() for s in publish.SERVICES)


# ---- command line -------------------------------------------------------------------------------------
def test_cli_full_manual_path(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", None)                 # no terminal: every question is answered "no"
    root = tmp_path / "p"
    assert kit_main(["wizard", "init", str(root), "--name", "Attendance study", "--domain", "education"]) == 0
    assert kit_main(["wizard", "advise", "--root", str(root)]) == 0
    assert "Nothing was changed" in capsys.readouterr().out
    assert kit_main(["wizard", "ask", "how do I derive seeds", "--root", str(root)]) == 0
    assert "seeds.md" in capsys.readouterr().out
    assert kit_main(["wizard", "count attendance by week", "--root", str(root)]) == 1          # free text means build
    out = capsys.readouterr().out
    assert NO_LLM in out and "verified=NO" in out
    assert kit_main(["wizard", "lock", "--root", str(root)]) == 1 and not (root / "freeze" / "FREEZE.json").exists()
    assert kit_main(["wizard", "publish", "--root", str(root)]) == 1
    assert "NOT READY TO PUBLISH" in capsys.readouterr().out
    assert kit_main(["wizard", "lock", "--root", str(root), "--yes", "--date", "2026-12-14"]) == 0
    assert "merkle_root" in capsys.readouterr().out
    (root / "LICENSE").write_text("CC BY 4.0\n", encoding="utf-8")
    assert kit_main(["sums", str(root)]) == 0 and kit_main(["status", str(root / "freeze" / "FREEZE.json"), "--root", str(root)]) == 0
    assert kit_main(["wizard", "publish", "--root", str(root)]) == 0
    assert "Nothing was uploaded" in capsys.readouterr().out and (root / "publish" / "OSF_REGISTRATION.md").is_file()
    assert kit_main(["wizard", "publish", "--root", str(root), "--upload", "zenodo"]) == 1
    assert "No token" in capsys.readouterr().out
    assert kit_main(["wizard", "publish", "--root", str(root), "--service", "orcid"]) == 0
    assert "DataCite" in capsys.readouterr().out
    assert kit_main(["wizard", "advise", "--root", str(root), "--strict"]) == 0


def test_cli_upload_without_a_terminal_uploads_nothing(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", None)
    root = frozen_project(tmp_path)
    http = FakeHTTP()
    code = wizard_main(["publish", "--root", str(root), "--upload", "github"], http=http, env={"GITHUB_TOKEN": "t"})
    assert code == 1 and http.calls == [] and "confirmation was not given" in capsys.readouterr().out


def test_cli_build_reports_llm_failure(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", None)
    root = project(tmp_path)
    (root / CONFIG_NAME).write_text(json.dumps({"provider": "ollama"}), encoding="utf-8")
    code = wizard_main(["build", "count the dogs", "--root", str(root), "--run"], transport=FakeLLM(OSError("connection refused")))
    out = capsys.readouterr().out
    assert code == 1 and WIZARD_ERROR in out and "connection refused" in out and "verified=NO" in out


def test_cli_config_and_bad_config(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", None)
    assert wizard_main(["config", "--root", str(tmp_path), "--provider", "ollama"]) == 0
    assert json.loads((tmp_path / CONFIG_NAME).read_text(encoding="utf-8"))["provider"] == "ollama"
    (tmp_path / CONFIG_NAME).write_text("{broken", encoding="utf-8")
    assert wizard_main(["advise", "--root", str(tmp_path)]) == 0
    assert "Working in local manual mode" in capsys.readouterr().out


def test_cli_otla(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", None)
    assert kit_main(["wizard", "otla", "the school well runs dry every summer", str(tmp_path / "well"), "--place", "Kheda"]) == 0
    assert (tmp_path / "well" / "COUNTING.md").is_file() and "talk to the people affected" in capsys.readouterr().out
