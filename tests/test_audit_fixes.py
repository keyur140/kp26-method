# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for the fixes that answer the read-only audit of 2026-12-19 (after v1.2.3). Each one fails on v1.2.3
unless its name says it checks that ordinary use still works. No network."""
import io
import json
import subprocess
import zipfile

import pytest

from kp26kit import check_report, freeze, number_check, precache_manifest, render, status, verify_sums, write_sums
from kp26kit import __main__ as cli
from kp26kit import master_seed_from_date, paths, sub_seed
from kp26kit.hashing import read_sums
from kp26kit.paths import UnsafePath, safe_name
from kp26kit.wizard import hook, publish
from kp26kit.wizard.privacy import secret_kinds

KEY = "ghp_" + "A1b2C3d4E5" * 4          # made up; it has the shape of a token and opens nothing


# ---- numbers without a leading zero ---------------------------------------------------------------------
@pytest.mark.parametrize("text", [".5", "-.5", "+.25", ".5%", ".5e-3", "(.5)", "p=.049"])
def test_a_number_without_its_leading_zero_is_still_checked(text):
    assert len(check_report(f"value {text}", [], {})) == 1
    assert len(number_check(f"value {text}", [])) == 1


def test_leading_dot_numbers_match_computed_values():
    assert number_check("It was .5, or .83, and fell by .5", [0.5, 0.8312, -0.5]) == []


@pytest.mark.parametrize("text", ["Done. 5", "wait...5"])
def test_a_full_stop_is_not_a_decimal_point(text):
    assert not any("." in tok for tok in number_check(text, []))


@pytest.mark.parametrize("text", ["v1.2.3", "file.5", "see .gitignore"])
def test_versions_and_file_names_are_not_numbers(text):
    assert number_check(text, []) == []


# ---- facts and formats ----------------------------------------------------------------------------------
@pytest.mark.parametrize("value", ["99% (made up)", "0.83", "½", True, None, [1]])
def test_a_fact_that_is_not_a_computed_number_is_refused(value):
    with pytest.raises(TypeError):
        render("Accuracy {{acc}}.", {"acc": value})
    shown = str(value)
    trace = [{"fact": "acc", "spec": "", "value": value, "shown": shown, "start": 0, "end": len(shown)}]
    assert any(p.startswith("BAD FACT acc") for p in check_report(shown, trace, {"acc": value}))


def test_a_text_fact_without_digits_still_works():
    facts = {"n": 5, "verdict": "as expected", "unused": "run 1"}
    text, trace = render("{{n}} items: {{verdict}}.", facts)
    assert text == "5 items: as expected." and check_report(text, trace, facts) == []


@pytest.mark.parametrize("spec", ["9>4", "0>5", ">100000000", ".1000000f", "100000d", "c", "x"])
def test_formats_that_can_change_or_flood_the_number_are_refused(spec):
    with pytest.raises(ValueError):
        render("{{a:" + spec + "}}", {"a": 5})
    trace = [{"fact": "a", "spec": spec, "value": 5, "shown": "9995", "start": 0, "end": 4}]
    assert any(p.startswith("BAD TRACE") for p in check_report("9995", trace, {"a": 5}))


@pytest.mark.parametrize("spec,shown", [("", "1234.5"), (".1f", "1234.5"), (",.2f", "1,234.50"), ("g", "1234.5"),
                                        (".2e", "1.23e+03"), ("+.0f", "+1234"), (".1%", "123450.0%"), ("abs|.1f", "1234.5")])
def test_ordinary_number_formats_still_work(spec, shown):
    text, trace = render("{{a:" + spec + "}}" if spec else "{{a}}", {"a": 1234.5})
    assert text == shown and check_report(text, trace, {"a": 1234.5}) == []


def test_the_command_line_refuses_a_text_number(tmp_path, capsys):
    (tmp_path / "t.md").write_text("{{acc}}", encoding="utf-8")
    (tmp_path / "f.json").write_text(json.dumps({"acc": "99%"}), encoding="utf-8")
    assert cli.main(["render", str(tmp_path / "t.md"), str(tmp_path / "f.json"), str(tmp_path / "o.md")]) == 2
    assert not (tmp_path / "o.md").exists() and "acc" in capsys.readouterr().out


# ---- the secret scan --------------------------------------------------------------------------------------
def test_a_key_in_a_large_file_stops_the_package(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "big.csv").write_text("1,2,3\n" * 1_000_000 + KEY + "\n", encoding="utf-8")
    out = tmp_path / "o.zip"
    with pytest.raises(publish.PublishRefused, match="big.csv: GITHUB_TOKEN"):
        publish.build_zip(root, out, "study-v1")
    assert not out.exists()


@pytest.mark.parametrize("before", range(0, 130, 13))
def test_a_key_across_the_edge_of_a_piece_is_seen(before):
    data = (" " * before + KEY + " " * 200).encode()
    assert secret_kinds(io.BytesIO(data), chunk=64, overlap=64) == ["GITHUB_TOKEN"]
    assert secret_kinds(io.BytesIO(b"plain text " * 100), chunk=64, overlap=64) == []


# ---- the package folder ----------------------------------------------------------------------------------
@pytest.mark.parametrize("top", ["../../evil", "/abs", "a/b", "a\\b", "..", ".", "", "-x", "C:x", "a..b", "a.", "a b", "a\n"])
def test_a_package_name_that_is_not_one_plain_folder_is_refused(tmp_path, top):
    root = tmp_path / "p"
    root.mkdir()
    (root / "a.txt").write_text("a", encoding="utf-8")
    with pytest.raises(publish.PublishRefused):
        publish.build_zip(root, tmp_path / "o.zip", top)
    assert not (tmp_path / "o.zip").exists()


def test_a_hostile_slug_is_refused_before_anything_is_written(tmp_path, monkeypatch):
    root = tmp_path / "p"
    (root / "freeze").mkdir(parents=True)
    (root / "freeze" / "FREEZE.json").write_text("{}", encoding="utf-8")
    (root / "study.yaml").write_text('slug: "../../evil"\nversion: "1"\n', encoding="utf-8")
    monkeypatch.setattr(publish, "preflight", lambda r: ([], []))
    with pytest.raises(publish.PublishRefused, match="plain package name"):
        publish.prepare(root)
    assert not (root / "publish").exists() and [p.name for p in tmp_path.iterdir()] == ["p"]


def test_an_ordinary_package_name_still_builds(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "a.txt").write_text("a", encoding="utf-8")
    publish.build_zip(root, tmp_path / "o.zip", "my-study_v1.2.3+build")
    assert zipfile.ZipFile(tmp_path / "o.zip").namelist() == ["my-study_v1.2.3+build/a.txt"]


# ---- the commit check and core.hooksPath -------------------------------------------------------------------
@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-global-config"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    root = tmp_path / "r"
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return root


def set_hooks_path(root, value):
    subprocess.run(["git", "-C", str(root), "config", "core.hooksPath", value], check=True)


def test_install_refuses_when_git_reads_hooks_from_elsewhere(repo, tmp_path):
    shared = tmp_path / "shared"
    shared.mkdir()
    set_hooks_path(repo, str(shared))
    with pytest.raises(hook.HookRefused, match="core.hooksPath"):
        hook.install(repo)
    assert not (repo / ".git" / "hooks" / "pre-commit").exists() and list(shared.iterdir()) == []


def test_status_says_when_an_installed_check_will_not_run(repo):
    hook.install(repo)
    assert hook.status(repo) == "installed"
    set_hooks_path(repo, "/dev/null")
    assert "will not run" in hook.status(repo)
    assert hook.remove(repo) is True


def test_a_hooks_path_that_names_the_usual_folder_is_fine(repo):
    set_hooks_path(repo, ".git/hooks")
    hook.install(repo)
    assert hook.status(repo) == "installed"


# ---- output paths, freeze fields, names ------------------------------------------------------------------
def test_lock_and_checksum_files_are_written_only_inside_the_project(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "a.txt").write_text("a", encoding="utf-8")
    for bad in ("../x", str(tmp_path / "x")):
        with pytest.raises(UnsafePath):
            write_sums(root, bad)
        with pytest.raises(UnsafePath):
            freeze(root, ["a.txt"], bad, "t", "2026-12-22")
    assert [p.name for p in tmp_path.iterdir()] == ["p"]


@pytest.mark.parametrize("label,date,seed", [("", "2026-12-22", 1), ("t", "not-a-date", 1), ("t", "2026-02-30", 1),
                                             ("t", "20261222", 1), ("t", "2026-12-22", "banana"), ("t", "2026-12-22", True)])
def test_a_freeze_with_a_bad_label_date_or_seed_is_refused(tmp_path, label, date, seed):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    with pytest.raises(ValueError):
        freeze(tmp_path, ["a.txt"], "L.json", label, date, seed)
    assert not (tmp_path / "L.json").exists()


@pytest.mark.parametrize("name", ["CON", "src/nul.txt", "a.txt:evil", "a.txt.", "a.txt ", "LPT1.md"])
def test_names_windows_reads_as_something_else_are_refused_there(monkeypatch, name):
    monkeypatch.setattr(paths, "_ON_WINDOWS", False)
    assert safe_name(name) == name                       # an ordinary name on Linux and macOS
    monkeypatch.setattr(paths, "_ON_WINDOWS", True)
    with pytest.raises(UnsafePath):
        safe_name(name)
    assert safe_name("src/console.txt") == "src/console.txt"


def test_file_names_with_spaces_at_the_ends_survive_the_checksum_file(tmp_path):
    names = [" lead.txt", "trail ", "mid dle.txt", "line\u2028sep.txt"]
    for n in names:
        (tmp_path / n).write_text(n, encoding="utf-8")
    write_sums(tmp_path, files=names)
    assert sorted(read_sums(tmp_path / "SHA256SUMS.txt")) == sorted(names)
    assert verify_sums(tmp_path) == []


def test_offline_file_list_encodes_names_that_are_not_plain_in_a_url(tmp_path):
    for n in ("a b#c?.txt", "100%.txt", "app@2.js"):
        (tmp_path / n).write_text("a", encoding="utf-8")
    urls = [e["url"] for e in precache_manifest(tmp_path, ["a b#c?.txt", "100%.txt", "app@2.js"], "/app")["entries"]]
    assert urls == ["/app/100%25.txt", "/app/a%20b%23c%3F.txt", "/app/app@2.js"]


# ---- seeds and help ----------------------------------------------------------------------------------------
def test_the_seed_formula_did_not_change_and_the_shared_name_is_documented():
    assert sub_seed(20261217, 1) == sub_seed(20261217, "1") == 3503830046
    from kp26kit import seeds
    assert 'sub_seed(m, "1")' in seeds.__doc__
    with pytest.raises(TypeError):
        master_seed_from_date(True)


def test_help_lists_the_wizard(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    assert "kp26kit wizard --help" in capsys.readouterr().out


def test_an_ordinary_freeze_still_works(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    freeze(tmp_path, ["a.txt"], "freeze/F.json", "t", "2026-12-22", 20261222, watch=["src/*"])
    assert status(tmp_path, "freeze/F.json")[0] == "MATCHES_FREEZE"
