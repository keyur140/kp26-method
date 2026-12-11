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


def test_cli_web(tmp_path, capsys):
    (tmp_path / "sw.js").write_text("self")
    assert main(["sri", str(tmp_path / "sw.js")]) == 0
    assert capsys.readouterr().out.startswith("sha384-")
    assert main(["precache", "precache.json", "sw.js", "--root", str(tmp_path)]) == 0
    assert json.loads((tmp_path / "precache.json").read_text())["entries"][0]["url"] == "/sw.js"
