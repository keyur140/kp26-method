# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Known-answer, determinism and "test the tests" checks for kp26kit."""
import hashlib
import json

import pytest

from kp26kit import (DEVIATION, MATCHES, FreezeBroken, SeedCollision, assert_disjoint, freeze,
                     master_seed_from_date, merkle_root, number_check, require_freeze, sha256_bytes,
                     sha256_file, status, sub_seed, verify_sums, write_sums)
from kp26kit.__main__ import main

ABC = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # FIPS 180-2 test vector


# ---- seeds -------------------------------------------------------------------------------------------
def test_master_seed_is_the_freeze_date():
    assert master_seed_from_date("2026-10-25") == 20261025
    assert master_seed_from_date("2026-11-08") == 20261108


def test_sub_seed_known_answer():
    digest = hashlib.sha256(b"20261026:items").digest()
    assert sub_seed(20261026, "items") == int.from_bytes(digest[:8], "big") % 2 ** 32


def test_sub_seed_is_deterministic_and_stream_specific():
    assert sub_seed(20261026, "learner", 3) == sub_seed(20261026, "learner", 3)
    seeds = {sub_seed(20261026, "learner", i) for i in range(1000)}
    assert len(seeds) == 1000
    assert sub_seed(20261026, "a") != sub_seed(20261027, "a")
    assert 0 <= sub_seed(20261026, "x") < 2 ** 32
    assert 0 <= sub_seed(20261026, "x", bits=8) < 256


def test_sub_seed_rejects_bad_input():
    with pytest.raises(TypeError):
        sub_seed("20261026", "x")
    with pytest.raises(ValueError):
        sub_seed(1, "x", bits=0)


def test_two_seed_rule_catches_overlap():
    assert_disjoint(["a", "b"], ["c", "d"])
    with pytest.raises(SeedCollision):
        assert_disjoint(["a", "b"], ["b", "c"])
    with pytest.raises(SeedCollision):
        assert_disjoint([{"q": "X"}], [{"q": "x"}], key=lambda d: d["q"].lower())


# ---- fingerprints --------------------------------------------------------------------------------------
def test_sha256_known_answer(tmp_path):
    assert sha256_bytes(b"abc") == ABC
    (tmp_path / "f").write_bytes(b"abc")
    assert sha256_file(tmp_path / "f") == ABC


def test_sums_round_trip_and_detect_change(tmp_path):
    (tmp_path / "a.txt").write_text("alpha")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("beta")
    sums = write_sums(tmp_path)
    assert set(sums) == {"a.txt", "sub/b.txt"}
    line = (tmp_path / "SHA256SUMS.txt").read_text().splitlines()[0]
    assert line == f"{sha256_bytes(b'alpha')}  a.txt"  # sha256sum format
    assert verify_sums(tmp_path) == []
    (tmp_path / "a.txt").write_text("alpha!")
    assert verify_sums(tmp_path) == ["CHANGED  a.txt"]
    (tmp_path / "sub" / "b.txt").unlink()
    assert "MISSING  sub/b.txt" in verify_sums(tmp_path)


def test_strict_reports_unlisted(tmp_path):
    (tmp_path / "a").write_text("1")
    write_sums(tmp_path)
    (tmp_path / "new").write_text("2")
    assert verify_sums(tmp_path) == []
    assert verify_sums(tmp_path, strict=True) == ["UNLISTED new"]


def test_merkle_root_known_answers():
    h = [sha256_bytes(bytes([i])) for i in range(3)]
    d = [bytes.fromhex(x) for x in h]
    sha = lambda b: hashlib.sha256(b).digest()
    assert merkle_root([]) == sha256_bytes(b"")
    assert merkle_root(h[:1]) == h[0]
    assert merkle_root(h[:2]) == sha(d[0] + d[1]).hex()
    assert merkle_root(h) == sha(sha(d[0] + d[1]) + sha(d[2] + d[2])).hex()
    assert merkle_root(h) != merkle_root([h[1], h[0], h[2]])  # order matters


# ---- freeze ------------------------------------------------------------------------------------------
def test_freeze_status_and_guard(tmp_path):
    (tmp_path / "plan.md").write_text("H1: x > y")
    data = freeze(tmp_path, ["plan.md"], "freeze/FREEZE.json", "demo", "2026-10-26", 20261026)
    assert data["master_seed"] == 20261026
    assert status(tmp_path, "freeze/FREEZE.json") == (MATCHES, [])
    require_freeze(tmp_path, "freeze/FREEZE.json")
    (tmp_path / "plan.md").write_text("H1: x >= y")
    state, changes = status(tmp_path, "freeze/FREEZE.json")
    assert state == DEVIATION and changes == ["CHANGED  plan.md"]
    with pytest.raises(FreezeBroken):
        require_freeze(tmp_path, "freeze/FREEZE.json")


def test_freeze_is_byte_reproducible(tmp_path):
    (tmp_path / "p").write_text("x")
    freeze(tmp_path, ["p"], "L1.json", "demo", "2026-10-26")
    freeze(tmp_path, ["p"], "L2.json", "demo", "2026-10-26")
    assert (tmp_path / "L1.json").read_bytes() == (tmp_path / "L2.json").read_bytes()


def test_edited_lock_file_is_caught(tmp_path):
    (tmp_path / "p").write_text("x")
    freeze(tmp_path, ["p"], "L.json", "demo", "2026-10-26")
    lock = json.loads((tmp_path / "L.json").read_text())
    (tmp_path / "p").write_text("y")
    lock["files"]["p"] = sha256_bytes(b"y")  # someone "fixes" the lock instead of re-freezing
    (tmp_path / "L.json").write_text(json.dumps(lock))
    state, changes = status(tmp_path, "L.json")
    assert state == DEVIATION and "LOCK FILE EDITED" in changes[0]


# ---- number checker ------------------------------------------------------------------------------------
def test_number_check_accepts_computed_and_rounded():
    computed = [0.8312, 4, 1234.5]
    text = "AUC was 0.83 (83.1%), 4 of 4 models passed, n = 1,234.5."
    assert number_check(text, computed) == []


def test_number_check_rejects_typed_numbers():
    assert number_check("AUC was 0.85 and 4 passed", [0.8312, 4]) == ["0.85"]
    assert number_check("In 2026 the AUC was 0.83", [0.8312]) == ["2026"]
    assert number_check("In 2026 the AUC was 0.83", [0.8312], allowed=["2026"]) == []


def test_number_check_handles_negatives():
    assert number_check("change of -0.12", [-0.1234]) == []
    assert number_check("change of −0.12", [-0.1234]) == []
    assert number_check("change of 0.12", [-0.1234]) == ["0.12"]


# ---- command line ------------------------------------------------------------------------------------
def test_cli_round_trip(tmp_path, capsys):
    (tmp_path / "plan.md").write_text("plan")
    assert main(["seed", "2026-10-26", "items"]) == 0
    assert capsys.readouterr().out.strip() == str(sub_seed(20261026, "items"))
    assert main(["freeze", "L.json", "plan.md", "--label", "t", "--date", "2026-10-26",
                 "--root", str(tmp_path)]) == 0
    assert main(["status", "L.json", "--root", str(tmp_path)]) == 0
    assert main(["sums", str(tmp_path)]) == 0
    assert main(["verify", str(tmp_path)]) == 0
    (tmp_path / "plan.md").write_text("changed")
    assert main(["status", "L.json", "--root", str(tmp_path)]) == 1
    assert main(["verify", str(tmp_path)]) == 1
    (tmp_path / "r.md").write_text("AUC 0.83")
    (tmp_path / "v.json").write_text("[0.8312]")
    assert main(["numcheck", str(tmp_path / "r.md"), str(tmp_path / "v.json")]) == 0
    (tmp_path / "r.md").write_text("AUC 0.90")
    assert main(["numcheck", str(tmp_path / "r.md"), str(tmp_path / "v.json")]) == 1


# ---- offline web apps ----------------------------------------------------------------------------------
def test_sri_known_answer(tmp_path):
    import base64
    from kp26kit import sri
    (tmp_path / "app.js").write_bytes(b"abc")
    expected = "sha384-" + base64.b64encode(hashlib.sha384(b"abc").digest()).decode()
    assert sri(tmp_path / "app.js") == expected
    assert sri(tmp_path / "app.js", "sha256") == "sha256-" + base64.b64encode(bytes.fromhex(ABC)).decode()
    with pytest.raises(ValueError):
        sri(tmp_path / "app.js", "md5")


def test_precache_manifest_changes_only_with_bytes(tmp_path):
    from kp26kit import precache_manifest
    (tmp_path / "index.html").write_text("<h1>hi</h1>")
    (tmp_path / "app.js").write_text("x")
    m1 = precache_manifest(tmp_path, ["index.html", "app.js"], "/app/")
    assert [e["url"] for e in m1["entries"]] == ["/app/app.js", "/app/index.html"]
    assert m1["entries"][0]["revision"] == sha256_bytes(b"x")
    assert precache_manifest(tmp_path, ["app.js", "index.html"], "/app/") == m1  # order-independent
    (tmp_path / "app.js").write_text("y")
    m2 = precache_manifest(tmp_path, ["index.html", "app.js"], "/app/")
    assert m2["entries"][1] == m1["entries"][1] and m2["entries"][0] != m1["entries"][0]
    assert m2["merkle_root"] != m1["merkle_root"]


def test_precache_manifest_root_binds_file_names(tmp_path):
    """1.2.3: the root is rule kp26-v2, so two files that swap contents no longer give the same root."""
    from kp26kit import merkle_root_paths, precache_manifest
    (tmp_path / "a.js").write_text("one")
    (tmp_path / "b.js").write_text("two")
    m1 = precache_manifest(tmp_path, ["a.js", "b.js"])
    assert m1["merkle_rule"] == "kp26-v2"
    assert m1["merkle_root"] == merkle_root_paths({"a.js": sha256_bytes(b"one"), "b.js": sha256_bytes(b"two")})
    (tmp_path / "a.js").write_text("two")
    (tmp_path / "b.js").write_text("one")
    m2 = precache_manifest(tmp_path, ["a.js", "b.js"])
    assert sorted(e["revision"] for e in m2["entries"]) == sorted(e["revision"] for e in m1["entries"])
    assert m2["merkle_root"] != m1["merkle_root"]


def test_cli_out_is_relative_to_root(tmp_path):
    """The commands shown in ANY_PROJECT.md: OUT is a name inside --root, not a path that repeats the root."""
    app = tmp_path / "app"
    app.mkdir()
    (app / "index.html").write_text("<h1>hi</h1>")
    assert main(["release", "version.json", "0.2.0", "index.html", "--root", str(app)]) == 0
    assert (app / "version.json").is_file()
    assert main(["precache", "precache.json", "index.html", "--root", str(app)]) == 0
    assert (app / "precache.json").is_file()


def test_cli_web(tmp_path, capsys):
    (tmp_path / "sw.js").write_text("self")
    assert main(["sri", str(tmp_path / "sw.js")]) == 0
    assert capsys.readouterr().out.startswith("sha384-")
    assert main(["precache", "precache.json", "sw.js", "--root", str(tmp_path)]) == 0
    assert json.loads((tmp_path / "precache.json").read_text())["entries"][0]["url"] == "/sw.js"


def test_release_manifest_and_update_check(tmp_path):
    from kp26kit import check_release, release_digest, release_manifest
    (tmp_path / "index.html").write_text("<p>v1</p>")
    (tmp_path / "packs").mkdir()
    (tmp_path / "packs" / "maths.json").write_text("{}")
    m = release_manifest(tmp_path, ["packs/maths.json", "index.html"], "0.1.0")
    lines = "".join(f"{k} {v}\n" for k, v in sorted(m["files"].items())).encode()
    assert m["digest"] == hashlib.sha256(lines).hexdigest()  # same rule an app re-computes in the browser
    assert m["version"] == "0.1.0+" + m["digest"][:12]
    assert check_release(tmp_path, m) == []
    (tmp_path / "packs" / "maths.json").write_text('{"x": 1}')  # a file damaged in transit
    assert check_release(tmp_path, m) == ["CHANGED  packs/maths.json"]
    forged = dict(m, files={**m["files"], "index.html": "0" * 64})  # list edited without its digest
    assert "LIST DAMAGED" in check_release(tmp_path, forged)[0]
    assert release_digest({}) == hashlib.sha256(b"").hexdigest()


def test_cli_release(tmp_path, capsys):
    (tmp_path / "app.js").write_text("v1")
    assert main(["release", "version.json", "0.2.0", "app.js", "--root", str(tmp_path)]) == 0
    assert main(["check-release", "version.json", "--root", str(tmp_path)]) == 0
    (tmp_path / "app.js").write_text("v1-broken")
    assert main(["check-release", "version.json", "--root", str(tmp_path)]) == 1
    assert "KEEP THE OLD VERSION" in capsys.readouterr().out


# ---- guards and the stricter number checker ------------------------------------------------------------
def _rows():
    return [{"t": t, "x": float(t)} for t in range(1, 13)]


def test_future_leak_check_passes_a_clean_feature_and_catches_a_leak():
    from kp26kit import future_leak_check
    lag = lambda rows: {r["t"]: sum(q["x"] for q in rows if q["t"] <= r["t"]) for r in rows}      # past only
    peek = lambda rows: {r["t"]: next((q["x"] for q in rows if q["t"] == r["t"] + 1), 0.0) for r in rows}  # sees t+1
    assert future_leak_check(lag, _rows(), "t", 6, ["x"], feature_time=lambda k: k) == []
    assert future_leak_check(peek, _rows(), "t", 6, ["x"], feature_time=lambda k: k) == [6]


def test_blind_terms():
    from kp26kit import blind_terms
    assert blind_terms("Series A rose 12% over 6 periods.", ["France", "FRA"]) == []
    found = blind_terms("France (FRA) rose in March 2021.", ["France", "FRA", "Channel"])
    assert found == ["France", "FRA", "2021", "march"]
    assert blind_terms("Francesca", ["France"]) == []  # whole words only


def test_number_check_significant_figures_and_direction():
    assert number_check("about 4,900 crossings", [4873]) == []
    assert number_check("about 5,000 crossings", [4873]) == []
    assert number_check("about 4,800 crossings", [4873]) == ["4,800"]
    assert number_check("deaths fell by 12%", [-0.12]) == []
    assert number_check("deaths fell by 12", [-12]) == []
    assert number_check("deaths were 12", [-12]) == ["12"]


# ---- v1.1.0: audit fixes -------------------------------------------------------------------------------
def test_merkle_paths_binds_paths_and_is_domain_separated():
    from kp26kit import merkle_root_paths
    a, b = sha256_bytes(b"A"), sha256_bytes(b"B")
    sha = lambda x: hashlib.sha256(x).digest()
    leaf = lambda p, h: sha(b"\x00" + p.encode() + b"\x00" + bytes.fromhex(h))
    assert merkle_root_paths({"x.txt": a}) == leaf("x.txt", a).hex()
    assert merkle_root_paths({"x.txt": a, "y.txt": b}) == sha(b"\x01" + leaf("x.txt", a) + leaf("y.txt", b)).hex()
    # rename keeps the same digests and the same order, but must change the root
    assert merkle_root_paths({"x.txt": a, "y.txt": b}) != merkle_root_paths({"x2.txt": a, "y.txt": b})
    # RFC 6962 split for 3 leaves: (l0, l1) then l2, no duplicated node
    c = sha256_bytes(b"C")
    l0, l1, l2 = leaf("a", a), leaf("b", b), leaf("c", c)
    assert merkle_root_paths({"a": a, "b": b, "c": c}) == sha(b"\x01" + sha(b"\x01" + l0 + l1) + l2).hex()
    assert merkle_root_paths({}) == sha256_bytes(b"")


def test_freeze_watch_catches_added_files(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1")
    (tmp_path / "plan.md").write_text("plan")
    d = freeze(tmp_path, ["plan.md"], "L.json", "t", "2026-12-11", watch=["src/*"])
    assert sorted(d["files"]) == ["plan.md", "src/a.py"] and d["merkle_rule"] == "kp26-v2"
    assert status(tmp_path, "L.json") == (MATCHES, [])
    (tmp_path / "src" / "__pycache__").mkdir()
    (tmp_path / "src" / "__pycache__" / "a.pyc").write_bytes(b"cache")  # caches are ignored
    assert status(tmp_path, "L.json") == (MATCHES, [])
    (tmp_path / "src" / "b.py").write_text("y = 2")  # a script added after the freeze
    state, changes = status(tmp_path, "L.json")
    assert state == DEVIATION and changes == ["ADDED    src/b.py"]


def test_old_v1_lock_files_still_verify(tmp_path):
    (tmp_path / "p").write_text("x")
    h = sha256_bytes(b"x")
    lock = {"kp26kit_lock": 1, "label": "old", "frozen_on": "2026-12-11", "master_seed": None,
            "files": {"p": h}, "merkle_root": merkle_root([h])}
    (tmp_path / "L.json").write_text(json.dumps(lock))
    assert status(tmp_path, "L.json") == (MATCHES, [])


def test_render_binds_every_number_to_a_fact():
    from kp26kit import check_report, render
    facts = {"acc": 0.8312, "n": 1234, "change": -0.12}
    text, trace = render("Accuracy {{acc:.1%}} on {{n:,}} items; errors fell by {{change:abs|.0%}}.", facts)
    assert text == "Accuracy 83.1% on 1,234 items; errors fell by 12%."
    assert [t["fact"] for t in trace] == ["acc", "n", "change"]
    assert check_report(text, trace, facts) == []
    # the right value under the wrong name cannot be produced: a typo is a KeyError, not a pass
    with pytest.raises(KeyError):
        render("{{accuracy:.1%}}", facts)
    edited = text.replace("83.1%", "85.0%")
    assert check_report(edited, trace, facts)[0].startswith("EDITED   acc")
    assert check_report(text, trace, dict(facts, acc=0.9))[0].startswith("STALE    acc")
    assert check_report(text + " Also 7 more.", trace, facts) == ["UNTRACED 7"]


def test_cli_render_and_check(tmp_path):
    (tmp_path / "t.md").write_text("AUC {{auc:.2f}}")
    (tmp_path / "f.json").write_text('{"auc": 0.8312}')
    out = str(tmp_path / "r.md")
    assert main(["render", str(tmp_path / "t.md"), str(tmp_path / "f.json"), out]) == 0
    assert (tmp_path / "r.md").read_text() == "AUC 0.83"
    assert main(["check-report", out, str(tmp_path / "f.json")]) == 0
    (tmp_path / "r.md").write_text("AUC 0.91")
    assert main(["check-report", out, str(tmp_path / "f.json")]) == 1
