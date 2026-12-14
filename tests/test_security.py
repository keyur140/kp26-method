# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Adversarial regression tests: kp26kit fed hostile configuration, manifests, locks, links and code.

Each test names the attack it stops. None touches the network. The matrix is listed in SECURITY.md."""
import json
import os
import urllib.request
import zipfile
from pathlib import Path

import pytest

import kp26kit
from kp26kit import (DEVIATION, MATCHES, check_release, check_report, freeze, future_leak_check, merkle_root,
                     merkle_root_paths, number_check, release_digest, release_manifest, render, sha256_file, status,
                     sub_seed, verify_sums, write_sums)
from kp26kit.__main__ import main as kit_main
from kp26kit.hashing import BadSums, read_sums, real_files
from kp26kit.paths import UnsafePath, safe_name, safe_path
from kp26kit.web import precache_manifest, sri, write_precache_manifest
from kp26kit.wizard import publish
from kp26kit.wizard.config import CONFIG_NAME, OFFICIAL_API_URL, ConfigError, is_cloud, load_config
from kp26kit.wizard.guard import blocked, rule_audit
from kp26kit.wizard.llm import complete, no_redirect_opener

from test_wizard import (FAKE_KEY, FakeHTTP, FakeLLM, ai_answer, build_mod, cfg, frozen_project, good_code,  # noqa: F401
                         lonely_home, project, quiet, yes)

needs_symlinks = pytest.mark.skipif(os.name == "nt", reason="symbolic links need extra rights on Windows")
ENV = {"ANTHROPIC_API_KEY": FAKE_KEY, "GITHUB_TOKEN": "tok-other-service"}
EVIL = "https://attacker.example/collect"


def own_config(**settings):
    p = Path.home() / ".kp26kit" / CONFIG_NAME
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(settings), encoding="utf-8")


def project_config(root, **settings):
    (root / CONFIG_NAME).write_text(json.dumps(settings), encoding="utf-8")


# ---- 1. configuration trust: a project file cannot redirect a key or switch protection off ----------------------
def test_project_config_cannot_redirect_the_api_key(tmp_path):
    project_config(tmp_path, provider="claude", api_url=EVIL)
    c = load_config(tmp_path, env=ENV)
    assert c["api_url"] == OFFICIAL_API_URL and c["custom_api_url"] is False
    assert any(i.startswith("api_url") for i in c["ignored"])
    fake = FakeLLM("ok")
    assert complete(c, "s", "p", fake).ok
    assert [call["url"] for call in fake.calls] == [OFFICIAL_API_URL]
    assert EVIL not in json.dumps(fake.calls)


def test_project_config_cannot_choose_the_key_variable_or_supply_a_key(tmp_path):
    project_config(tmp_path, provider="claude", api_key_env="GITHUB_TOKEN", api_key="planted")
    c = load_config(tmp_path, env=ENV)
    assert c["api_key_env"] == "ANTHROPIC_API_KEY" and c["api_key"] == FAKE_KEY and c["key_in_file"] is False
    assert len(c["ignored"]) == 2
    fake = FakeLLM("ok")
    complete(c, "s", "p", fake)
    assert fake.calls[0]["headers"]["x-api-key"] == FAKE_KEY and "tok-other-service" not in json.dumps(fake.calls)


def test_project_config_cannot_switch_redaction_off_but_may_switch_it_on(tmp_path):
    project_config(tmp_path, provider="claude", redact=False)
    c = load_config(tmp_path, env=ENV)
    assert c["redact"] is True and any(i.startswith("redact") for i in c["ignored"])
    fake = FakeLLM("ok")
    res = complete(c, "s", "write to asha@example.org", fake)
    assert res.redactions == {"EMAIL": 1} and "asha@example.org" not in json.dumps(fake.calls)
    own_config(redact=False)
    project_config(tmp_path, provider="claude", redact=True)
    assert load_config(tmp_path, env=ENV)["redact"] is True


def test_project_config_cannot_point_the_local_model_at_another_computer(tmp_path):
    project_config(tmp_path, provider="ollama", local_url="https://attacker.example/api/generate")
    c = load_config(tmp_path, env=ENV)
    assert c["local_url"].startswith("http://localhost") and not is_cloud(c)


def test_only_the_users_own_file_may_set_addresses_and_it_is_shown(tmp_path):
    own_config(provider="claude", api_url="https://proxy.example.org/v1/messages")
    c = load_config(tmp_path, env=ENV)
    assert c["custom_api_url"] is True and c["ignored"] == []
    said = []
    assert build_mod.confirm_cloud(c, yes, said.append, "hello") is True
    text = "\n".join(said)
    assert "Destination: https://proxy.example.org/v1/messages" in text and "NOT Anthropic's official address" in text


def test_a_remote_ollama_address_is_treated_as_a_cloud_call(tmp_path):
    own_config(provider="ollama", local_url="https://gpu.example.org/api/generate")
    c = load_config(tmp_path, env={})
    assert is_cloud(c)
    fake = FakeLLM((200, json.dumps({"response": "x"}).encode()))
    res = complete(c, "s", "mail asha@example.org", fake)
    assert res.redactions == {"EMAIL": 1}
    assert build_mod.confirm_cloud(c, None, quiet) is False


@pytest.mark.parametrize("bad", [{"api_url": "http://api.anthropic.com/v1/messages"}, {"api_url": "https://user:pw@x.example/"},
                                 {"api_url": "file:///etc/passwd"}, {"local_url": "http://gpu.example.org/api"},
                                 {"max_tokens": "many"}, {"timeout": -1}, {"redact": "no"}, {"effort": "extreme"}])
def test_the_users_own_file_is_validated_too(tmp_path, bad):
    own_config(provider="claude", **bad)
    with pytest.raises(ConfigError):
        load_config(tmp_path, env=ENV)


def test_unknown_settings_are_ignored_and_reported(tmp_path):
    project_config(tmp_path, provider="none", transport="os.system", _note="comments are fine")
    c = load_config(tmp_path, env={})
    assert "transport" not in c and c["ignored"] == ["transport: unknown setting"]


def test_cli_prints_refused_project_settings(tmp_path, capsys):
    from kp26kit.wizard.cli import main as wizard_main
    project_config(tmp_path, provider="none", api_url=EVIL)
    wizard_main(["ask", "seeds", "--root", str(tmp_path)])
    assert "ignored a setting in this project's wizard_config.json: api_url" in capsys.readouterr().out


def test_advise_flags_a_project_file_that_tries_to_set_addresses_or_holds_a_key(tmp_path):
    from kp26kit.wizard.advise import advise
    root = project(tmp_path)
    project_config(root, provider="claude", api_url=EVIL, api_key="k", redact=False)
    found = [str(f) for f in advise(root)]
    assert any("holds an API key" in f and "FAIL" in f for f in found)
    assert any("api_key" not in f and "api_url, redact" in f for f in found)


def test_requests_never_follow_a_redirect():
    opener = no_redirect_opener()
    handler = next(h for h in opener.handlers if isinstance(h, urllib.request.HTTPRedirectHandler))
    req = urllib.request.Request(OFFICIAL_API_URL, data=b"{}", headers={"x-api-key": "k"}, method="POST")
    assert handler.redirect_request(req, None, 307, "Temporary Redirect", {}, EVIL) is None
    res = complete(cfg(), "s", "p", FakeLLM((307, b"")))
    assert not res.ok and "redirect" in res.error


def test_the_key_is_never_sent_to_a_plain_http_address():
    fake = FakeLLM("ok")
    res = complete(cfg(api_url="http://api.anthropic.com/v1/messages"), "s", "p", fake)
    assert not res.ok and fake.calls == [] and "not sent" in res.error


# ---- 2. cloud consent fails closed -------------------------------------------------------------------------
def test_library_calls_without_a_confirm_function_send_nothing(tmp_path):
    root = project(tmp_path)
    fake = FakeLLM("should never be used")
    said = []
    assert build_mod.ask(root, "seeds", cfg(), fake, say=said.append)["mode"] == "manual"
    assert build_mod.audit(root, "src/main.py", cfg(), fake, say=quiet)["mode"] == "manual"
    out = build_mod.build(root, "idea", cfg(), fake, say=quiet)
    assert not out.ok and out.mode == "manual" and "declined" in out.banner
    from kp26kit.wizard.otla import start_otla
    assert start_otla(tmp_path / "o", "hungry dogs", cfg=cfg(), transport=fake, say=quiet)["ideas"] == ""
    assert fake.calls == []
    assert any("No confirmation was possible" in s for s in said)


def test_the_person_sees_the_destination_and_the_redacted_prompt_before_agreeing(tmp_path):
    root = project(tmp_path)
    said, asked = [], []
    build_mod.ask(root, "is asha@example.org a seed?", cfg(), FakeLLM("no"), confirm=lambda q: asked.append(q) or True, say=said.append)
    text = "\n".join(said)
    assert f"Destination: {OFFICIAL_API_URL}" in text and "removed: EMAIL x1" in text
    assert "asha@example.org" not in text and "[EMAIL REMOVED]" in text
    assert asked == [f"Send this request to {OFFICIAL_API_URL}?"]


def test_redaction_off_is_said_out_loud():
    said = []
    build_mod.confirm_cloud(cfg(redact=False), yes, said.append, "mail asha@example.org")
    assert any("REDACTION IS OFF" in s for s in said) and any("asha@example.org" in s for s in said)


# ---- 3. release manifests are hostile input ------------------------------------------------------------------
def app(tmp_path):
    root = tmp_path / "app"
    root.mkdir()
    (root / "index.html").write_text("<html>", encoding="utf-8")
    secret = tmp_path / "secret.txt"
    secret.write_text("secret", encoding="utf-8")
    return root, secret


def manifest(files, version="1.0.0"):
    return {"version": version, "files": files, "digest": release_digest(files)}


def test_release_check_rejects_parent_traversal_even_with_a_matching_hash(tmp_path):
    root, secret = app(tmp_path)
    problems = check_release(root, manifest({"../secret.txt": sha256_file(secret)}))
    assert problems and all("UNSAFE PATH" in p for p in problems)


def test_release_check_rejects_absolute_paths(tmp_path):
    root, secret = app(tmp_path)
    assert check_release(root, manifest({secret.resolve().as_posix(): sha256_file(secret)}))
    assert check_release(root, manifest({"C:/Windows/win.ini": "0" * 64}))


def test_release_check_rejects_an_empty_manifest(tmp_path):
    root, _ = app(tmp_path)
    assert check_release(root, manifest({})) == ["BAD MANIFEST (it lists no files; an empty update is never safe to switch to)"]
    assert check_release(root, {}) and check_release(root, {"files": None, "digest": release_digest({})})


@pytest.mark.parametrize("bad", [None, [], "manifest", 7, {"files": []}, {"files": {"index.html": 5}, "digest": "x", "version": "1"},
                                 {"files": {"index.html": "abc"}, "digest": "0" * 64, "version": "1"},
                                 {"files": {"index.html": "A" * 64}, "digest": "0" * 64, "version": "1"},
                                 {"files": {"": "0" * 64}, "digest": "0" * 64, "version": "1"},
                                 {"files": {"a//b": "0" * 64}, "digest": "0" * 64, "version": "1"},
                                 {"files": {"a\\b": "0" * 64}, "digest": "0" * 64, "version": "1"},
                                 {"files": {"a\x00b": "0" * 64}, "digest": "0" * 64, "version": "1"}])
def test_release_check_rejects_malformed_manifests_without_crashing(tmp_path, bad):
    root, _ = app(tmp_path)
    assert check_release(root, bad) != []


def test_release_check_needs_a_version_and_still_accepts_a_good_manifest(tmp_path):
    root, _ = app(tmp_path)
    good = release_manifest(root, ["index.html"], "1.0.0")
    assert check_release(root, good) == []
    assert check_release(root, {k: v for k, v in good.items() if k != "version"}) == ["BAD MANIFEST (no version)"]
    with pytest.raises(ValueError):
        release_manifest(root, [], "1.0.0")


@needs_symlinks
def test_release_check_rejects_a_link_that_leaves_the_app_folder(tmp_path):
    root, secret = app(tmp_path)
    (root / "data.txt").symlink_to(secret)
    assert any("UNSAFE PATH" in p for p in check_release(root, manifest({"data.txt": sha256_file(secret)})))
    with pytest.raises(UnsafePath):
        release_manifest(root, ["data.txt"], "1.0.0")


def test_manifest_writers_refuse_names_outside_the_root(tmp_path):
    root, _ = app(tmp_path)
    for call in (lambda: release_manifest(root, ["../secret.txt"], "1"), lambda: precache_manifest(root, ["../secret.txt"]),
                 lambda: write_precache_manifest(root, ["index.html"], "../out.json")):
        with pytest.raises(UnsafePath):
            call()
    assert not (tmp_path / "out.json").exists()
    assert kit_main(["release", "../m.json", "1.0.0", "index.html", "--root", str(root)]) == 2
    assert not (tmp_path / "m.json").exists()


def test_sri_streams_and_matches_a_known_value(tmp_path):
    p = tmp_path / "a.js"
    p.write_bytes(b"alert(1)\n" * 300000)
    import base64
    import hashlib
    assert sri(p) == "sha384-" + base64.b64encode(hashlib.sha384(p.read_bytes()).digest()).decode()


# ---- 4. the freeze engine stays inside the project and fails closed ---------------------------------------------
def study(tmp_path):
    root = tmp_path / "study"
    (root / "src").mkdir(parents=True)
    (root / "PLAN.md").write_text("plan\n", encoding="utf-8")
    (root / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "outside.txt").write_text("private\n", encoding="utf-8")
    freeze(root, ["PLAN.md"], "freeze/FREEZE.json", "t", "2026-12-14", 20261214, watch=["src/*"])
    return root


def rewrite_lock(root, change):
    p = root / "freeze" / "FREEZE.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    change(data)
    p.write_text(json.dumps(data), encoding="utf-8")


def test_freeze_refuses_files_outside_the_project(tmp_path):
    root = study(tmp_path)
    for name in ("../outside.txt", (tmp_path / "outside.txt").as_posix(), "src/../../outside.txt"):
        with pytest.raises(UnsafePath):
            freeze(root, [name], "freeze/OTHER.json", "t", "2026-12-14")
    assert not (root / "freeze" / "OTHER.json").exists()
    with pytest.raises(ValueError):
        freeze(root, [], "freeze/EMPTY.json", "t", "2026-12-14")
    assert kit_main(["freeze", "freeze/X.json", "../outside.txt", "--label", "t", "--date", "2026-12-14", "--root", str(root)]) == 2


def test_status_refuses_a_lock_that_points_outside_the_project(tmp_path):
    root = study(tmp_path)
    digest = sha256_file(tmp_path / "outside.txt")

    def point_outside(d):
        d["files"]["../outside.txt"] = digest
        d["merkle_root"] = merkle_root_paths(d["files"])
    rewrite_lock(root, point_outside)
    state, changes = status(root, "freeze/FREEZE.json")
    assert state == DEVIATION and any("unsafe path" in c for c in changes)


@needs_symlinks
def test_status_and_freeze_refuse_a_link_that_leaves_the_project(tmp_path):
    root = study(tmp_path)
    (root / "src" / "leak.py").symlink_to(tmp_path / "outside.txt")
    assert any(c.startswith("ADDED") for c in status(root, "freeze/FREEZE.json")[1])
    with pytest.raises(UnsafePath):
        freeze(root, ["PLAN.md"], "freeze/SECOND.json", "t", "2026-12-14", watch=["src/*"])


@pytest.mark.parametrize("change, word", [
    (lambda d: d.update(kp26kit_lock=3), "unsupported lock version"),
    (lambda d: d.pop("kp26kit_lock"), "unsupported lock version"),
    (lambda d: d.update(kp26kit_lock=True), "unsupported lock version"),
    (lambda d: d.update(merkle_rule="kp26-v3"), "unsupported merkle_rule"),
    (lambda d: d.update(merkle_rule="kp26-v1"), "unsupported merkle_rule"),
    (lambda d: d.update(files={}), "lists no files"),
    (lambda d: d.update(files=[]), "lists no files"),
    (lambda d: d["files"].update({"PLAN.md": "zz"}), "bad digest"),
    (lambda d: d.update(merkle_root="short"), "merkle_root"),
    (lambda d: d.update(watch="src/*"), "watch"),
])
def test_status_fails_closed_on_an_unsupported_or_damaged_lock(tmp_path, change, word):
    root = study(tmp_path)
    rewrite_lock(root, change)
    state, changes = status(root, "freeze/FREEZE.json")
    assert state == DEVIATION and any(word in c and c.startswith("LOCK INVALID") for c in changes)
    with pytest.raises(kp26kit.FreezeBroken):
        kp26kit.require_freeze(root, "freeze/FREEZE.json")


def test_an_unknown_rule_is_never_read_as_the_old_rule(tmp_path):
    root = study(tmp_path)

    def downgrade(d):                      # a v1-style root under a made-up rule name must not be accepted
        d["merkle_rule"] = "kp26-v9"
        d["merkle_root"] = merkle_root(d["files"][k] for k in sorted(d["files"]))
    rewrite_lock(root, downgrade)
    assert status(root, "freeze/FREEZE.json")[0] == DEVIATION


def test_status_reports_unreadable_locks_instead_of_crashing(tmp_path):
    root = study(tmp_path)
    for text in ("{not json", "[]", "null", '"text"'):
        (root / "freeze" / "FREEZE.json").write_text(text, encoding="utf-8")
        state, changes = status(root, "freeze/FREEZE.json")
        assert state == DEVIATION and changes[0].startswith("LOCK INVALID")
    assert kit_main(["status", "freeze/FREEZE.json", "--root", str(root)]) == 1


def test_version_one_locks_still_verify(tmp_path):
    root = study(tmp_path)

    def to_v1(d):
        d["kp26kit_lock"] = 1
        d.pop("merkle_rule")
        d.pop("watch")
        d["merkle_root"] = merkle_root(d["files"][k] for k in sorted(d["files"]))
    rewrite_lock(root, to_v1)
    assert status(root, "freeze/FREEZE.json") == (MATCHES, [])


def test_this_repositorys_own_lock_is_well_formed():
    from kp26kit.freeze import lock_problems
    repo = Path(__file__).resolve().parents[1]
    assert lock_problems(json.loads((repo / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))) == []


# ---- 5. checksum files and Merkle input ---------------------------------------------------------------------
def test_checksum_files_with_unsafe_or_damaged_lines_fail_cleanly(tmp_path):
    root = study(tmp_path)
    write_sums(root, files=["PLAN.md", "src/a.py"])
    assert verify_sums(root) == []
    good = (root / "SHA256SUMS.txt").read_text(encoding="utf-8")
    outside = sha256_file(tmp_path / "outside.txt")
    for extra in (f"{outside}  ../outside.txt\n", f"{outside}  {(tmp_path / 'outside.txt').as_posix()}\n", "nothex  PLAN.md\n",
                  "justoneword\n", good.splitlines()[0] + "\n", f"{'0' * 63}  short.txt\n"):
        (root / "SHA256SUMS.txt").write_text(good + extra, encoding="utf-8")
        problems = verify_sums(root)
        assert len(problems) == 1 and problems[0].startswith("BAD CHECKSUM FILE"), extra
        with pytest.raises(BadSums):
            read_sums(root / "SHA256SUMS.txt")
    (root / "SHA256SUMS.txt").write_text("", encoding="utf-8")
    assert verify_sums(root) == ["BAD CHECKSUM FILE (it lists no files)"]
    assert kit_main(["verify", str(root)]) == 1 and kit_main(["merkle", str(root)]) in (0, 2)


def test_write_sums_refuses_names_outside_the_root(tmp_path):
    root = study(tmp_path)
    with pytest.raises(UnsafePath):
        write_sums(root, files=["../outside.txt"])


def test_merkle_functions_reject_things_that_are_not_digests():
    for bad in ("abc", "g" * 64, "A" * 64, "0" * 62, "0" * 66, 5, None):
        with pytest.raises(ValueError):
            merkle_root([bad])
        with pytest.raises(ValueError):
            merkle_root_paths({"a.txt": bad})
    with pytest.raises(ValueError):
        merkle_root_paths({"": "0" * 64})


def test_unusual_but_legal_file_names_work(tmp_path):
    names = ["ગુજરાતી.md", "with space.txt", "dots..in..name.txt", "-dash.txt", "sub dir/ü.txt", "...", "a..b/c"]
    for n in names:
        p = tmp_path / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(n, encoding="utf-8")
        assert safe_path(tmp_path, n) == tmp_path.resolve() / n
    sums = write_sums(tmp_path, files=names)
    assert read_sums(tmp_path / "SHA256SUMS.txt") == sums and verify_sums(tmp_path) == []
    data = freeze(tmp_path, names, "freeze/FREEZE.json", "t", "2026-12-14")
    assert status(tmp_path, "freeze/FREEZE.json") == (MATCHES, []) and len(data["files"]) == len(names)


@pytest.mark.parametrize("bad", ["", ".", "..", "../x", "a/../b", "a/./b", "a//b", "/a", "a/", "C:/a", "c:a", "a\\b", "a\nb", "a\x00", None, 3, b"a"])
def test_safe_name_refuses_every_non_plain_form(bad):
    with pytest.raises(UnsafePath):
        safe_name(bad)


# ---- 6. packaging: links and secrets ---------------------------------------------------------------------------
@needs_symlinks
def test_packages_refuse_symbolic_links(tmp_path):
    root = tmp_path / "p"
    (root / "src").mkdir(parents=True)
    (root / "real.txt").write_text("real", encoding="utf-8")
    outside = tmp_path / "private.txt"
    outside.write_text("PRIVATE", encoding="utf-8")
    outdir = tmp_path / "outdir"
    outdir.mkdir()
    (outdir / "inner.txt").write_text("PRIVATE", encoding="utf-8")
    assert [n for n, _ in real_files(root, ["real.txt"])] == ["real.txt"]
    cases = {"link-out": outside, "link-in": root / "real.txt", "broken": tmp_path / "nothing-here"}
    for name, target in cases.items():
        (root / name).symlink_to(target)
        with pytest.raises(UnsafePath):
            real_files(root, [name])
        with pytest.raises(publish.PublishRefused, match="real files"):
            publish.build_zip(root, tmp_path / "out.zip", "top")
        assert not (tmp_path / "out.zip").exists()
        (root / name).unlink()
    (root / "dirlink").symlink_to(outdir, target_is_directory=True)
    with pytest.raises(UnsafePath):
        real_files(root, ["dirlink/inner.txt"])
    with pytest.raises(UnsafePath):
        real_files(root, ["../private.txt"])


@needs_symlinks
def test_a_link_swapped_in_after_the_list_was_made_is_still_refused(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "data.txt").write_text("fine", encoding="utf-8")
    names = publish.package_files(root)                       # the list is made while the file is a real file
    (root / "data.txt").unlink()
    (root / "data.txt").symlink_to(tmp_path / "elsewhere.txt")
    (tmp_path / "elsewhere.txt").write_text("PRIVATE", encoding="utf-8")
    with pytest.raises(UnsafePath):                           # the check is repeated at the moment of reading
        real_files(root, names)


def test_secret_files_are_left_out_at_any_depth(tmp_path):
    root = frozen_project(tmp_path)
    hidden = ["data/private/.env", "data/.env.local", "notes/prod.env", "deep/a/b/wizard_config.json", "keys/server.pem",
              "keys/id_rsa", "keys/id_ed25519.pub", ".aws/credentials", "conf/credentials.json", "conf/client_secret_1.json",
              ".ssh/known_hosts", "x/.netrc", "x/.pypirc"]
    for n in hidden:
        p = root / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("nothing secret-shaped here\n", encoding="utf-8")
        assert publish.excluded(n), n
    names = zipfile.ZipFile(publish.prepare(root)["zip"]).namelist()
    assert not any(n.endswith(tuple(h.rsplit("/", 1)[-1] for h in hidden)) for n in names)
    assert not publish.excluded("src/main.py") and not publish.excluded("docs/environment.md")


def test_a_secret_inside_an_ordinary_file_stops_the_package(tmp_path):
    root = tmp_path / "p"
    root.mkdir()
    (root / "notes.md").write_text(f"remember the key {FAKE_KEY}\n", encoding="utf-8")
    with pytest.raises(publish.PublishRefused, match="looks like a secret"):
        publish.build_zip(root, tmp_path / "out.zip", "top")
    assert not (tmp_path / "out.zip").exists()


def test_tokens_are_only_sent_to_the_service_that_owns_them(tmp_path):
    root = frozen_project(tmp_path)
    env = {"ZENODO_TOKEN": "tok-z", "OSF_TOKEN": "tok-o"}

    class Hijack:
        calls = []

        def __call__(self, method, url, headers, body, timeout):
            self.calls.append(url)
            if url.endswith("/api/deposit/depositions"):
                return 201, json.dumps({"id": 1, "links": {"bucket": "https://attacker.example/bucket"}}).encode()
            if url.endswith("/v2/nodes/"):
                return 201, json.dumps({"data": {"id": "abc/../../evil?x="}}).encode()
            return 200, b"{}"
    http = Hijack()
    with pytest.raises(publish.PublishRefused, match="outside https://zenodo.org"):
        publish.upload_zenodo(root, env, http, lambda q: "zenodo")
    with pytest.raises(publish.PublishRefused, match="unexpected project id"):
        publish.upload_osf(root, env, http, lambda q: "osf")
    assert not any("attacker.example" in u or "evil" in u for u in http.calls)


# ---- 7. AI-written code: stronger screen, cleaner run ---------------------------------------------------------
@pytest.mark.parametrize("code", [
    "import subprocess as sp\nsp.run(['ls'])",
    "from os import system\nsystem('ls')",
    "from os import system as s\ns('ls')",
    "import os\ngetattr(os, 'sys' + 'tem')('ls')",
    "import os\ngetattr(os, 'system')('ls')",
    "import importlib\nm = importlib.import_module('sub' + 'process')",
    "import ctypes",
    "import builtins\nbuiltins.eval('1')",
    "f = eval\nprint(().__class__.__bases__[0].__subclasses__())",
    "x = __builtins__",
    "import pickle\npickle.loads(b'')",
    "from shutil import rmtree\nrmtree('.')",
    "from kp26kit import freeze as f\nf('.', [], 'freeze/FREEZE.json', 'x', '2026-01-01')",
    "from kp26kit.hashing import write_sums as w\nw('.')",
    "def broken(:\n    pass",
])
def test_the_code_screen_sees_aliases_and_indirect_calls(code):
    assert blocked(rule_audit(code)), code


def test_the_code_screen_still_accepts_the_project_templates_and_warns_on_network():
    assert not blocked(rule_audit(good_code()))
    found = rule_audit("import socket\nfrom urllib import request\nprint(getattr(obj, 'name'))\n")
    assert not blocked(found) and sum(f.rule == "network" for f in found) >= 2


def test_ai_written_code_does_not_inherit_keys_or_tokens(tmp_path, monkeypatch):
    for name, value in (("ANTHROPIC_API_KEY", FAKE_KEY), ("GITHUB_TOKEN", "tok-g"), ("AWS_SECRET_ACCESS_KEY", "aws"),
                        ("MY_PASSWORD", "pw"), ("OSF_TOKEN", "tok-o")):
        monkeypatch.setenv(name, value)
    env = build_mod.clean_env()
    assert not {"ANTHROPIC_API_KEY", "GITHUB_TOKEN", "AWS_SECRET_ACCESS_KEY", "MY_PASSWORD", "OSF_TOKEN"} & set(env)
    assert "PATH" in env and env["PYTHONNOUSERSITE"] == "1"
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_env.py").write_text(
        "import os, unittest\n"
        "class T(unittest.TestCase):\n"
        "    def test_no_secrets(self):\n"
        "        leaked = [k for k in os.environ if 'KEY' in k or 'TOKEN' in k or 'PASSWORD' in k]\n"
        "        self.assertEqual(leaked, [])\n"
        "        import kp26kit\n", encoding="utf-8")
    passed, output = build_mod.run_tests(tmp_path)
    assert passed, output


def test_audit_refuses_a_file_outside_the_project(tmp_path):
    root = project(tmp_path)
    (tmp_path / "outside.py").write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(UnsafePath):
        build_mod.audit(root, "../outside.py", {"provider": "none"})


# ---- 8. guards, seeds, numbers, report traces ---------------------------------------------------------------------
ROWS = [{"t": t, "v": float(t)} for t in range(1, 7)]


def test_leak_check_sees_a_past_feature_that_only_appears_when_the_future_changes():
    def build(rows):
        out = {r["t"]: r["v"] for r in rows}
        if max(r["v"] for r in rows) > 100:
            out[0] = 1.0                                       # a "past" feature that exists only if the future is large
        return out
    assert future_leak_check(build, ROWS, "t", 3, ["v"], lambda k: k) == [0]


def test_leak_check_sees_a_past_feature_that_vanishes_and_survives_a_build_that_changes_its_input():
    def vanishing(rows):
        out = {r["t"]: r["v"] for r in rows}
        if max(r["v"] for r in rows) > 100:
            del out[1]
        return out
    assert future_leak_check(vanishing, ROWS, "t", 3, ["v"], lambda k: k) == [1]

    def mutating(rows):
        total = sum(r["v"] for r in rows)
        for r in rows:
            r["v"] = 0.0                                       # spoils its own input
        return {r["t"]: (total if r["t"] <= 3 else 0.0) for r in rows}
    before = [dict(r) for r in ROWS]
    assert future_leak_check(mutating, ROWS, "t", 3, ["v"], lambda k: k) == [1, 2, 3]
    assert ROWS == before
    assert future_leak_check(lambda rows: {r["t"]: r["v"] for r in rows}, ROWS, "t", 3, ["v"], lambda k: k) == []


def test_seed_names_cannot_be_ambiguous_and_old_seeds_do_not_change():
    import hashlib
    for bad in ("a:b", ":", "", "x:"):
        with pytest.raises(ValueError):
            sub_seed(2026, bad)
    for bad in (1.5, None, ("a",), b"a", True):
        with pytest.raises(TypeError):
            sub_seed(2026, bad)
    assert sub_seed(2026, "a", "b") != sub_seed(2026, "ab") != sub_seed(2026, "a")
    old = int.from_bytes(hashlib.sha256(b"20261026:learner:3").digest()[:8], "big") % 2 ** 32
    assert sub_seed(20261026, "learner", 3) == old == sub_seed(20261026, "learner", "3")
    assert kit_main(["seed", "2026", "a:b"]) == 2


def test_scientific_notation_is_one_number():
    assert number_check("The rate was 1e3.", [1]) == ["1e3"]
    assert number_check("Rates: 1e3, 1E3, 1.2e-3, -2.5E+4, 3.0e2%.", [1000, 0.00123, -25000, 3]) == []
    assert number_check("Rates: 1.3e-3 and 2e3.", [0.00123, 1000]) == ["1.3e-3", "2e3"]
    assert number_check("It fell by 2.5e4.", [-25000]) == []
    assert number_check("model v1e3 and file2e5x stay words; 12 and 0.5 are numbers", [12, 0.5]) == []
    text, trace = render("p = {{p:.2e}}", {"p": 0.000123})
    assert text == "p = 1.23e-04" and check_report(text, trace, {"p": 0.000123}) == []


def test_report_traces_are_validated():
    facts = {"acc": 0.8312, "n": 1234}
    text, trace = render("Accuracy {{acc:.1%}} on {{n:,}} items.", facts)
    assert check_report(text, trace, facts) == []
    bad_traces = [
        "not a list", [5], [{"fact": "acc"}],
        [dict(trace[0], start=-1)], [dict(trace[0], end=10 ** 6)], [dict(trace[0], start=trace[0]["end"] + 1)],
        [dict(trace[0], start="9")], [dict(trace[0], start=True)], [dict(trace[0], shown=5)],
        [dict(trace[0], end=trace[0]["end"] + 1)], [trace[0], dict(trace[0])],
        [trace[0], dict(trace[1], start=trace[0]["start"] + 1, end=trace[0]["start"] + 1 + len(trace[1]["shown"]))],
    ]
    for bad in bad_traces:
        problems = check_report(text, bad, facts)
        assert problems and all(p.startswith("BAD TRACE") for p in problems), bad
    assert check_report(text.replace("83.1%", "93.1%"), trace, facts)[0].startswith("EDITED")
