# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The Hello, KP26 World example: it reproduces its published bytes, and it stops when anything is changed."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "hello-kp26-world"
FILES = ["PLAN.md", "hello.py", "report_template.md", "SHA256SUMS.txt", "freeze/FREEZE.json"]
RESULTS = ["results/facts.json", "results/report.md", "results/report.md.trace.json"]


@pytest.fixture()
def copy(tmp_path):
    """A copy of the example with no results, so the run has to make them itself."""
    for name in FILES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(EXAMPLE / name, tmp_path / name)
    return tmp_path


def run(folder):
    return subprocess.run([sys.executable, str(folder / "hello.py")], capture_output=True, text=True,
                          env={"PYTHONPATH": str(ROOT / "src")}, timeout=60)


def test_a_fresh_run_reproduces_the_published_bytes(copy):
    out = run(copy)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Hello, KP26 World!" in out.stdout
    assert "492 heads in 1,000 flips (49.2%): as expected." in out.stdout
    for name in RESULTS:
        assert (copy / name).read_bytes() == (EXAMPLE / name).read_bytes(), name


def test_all_six_habits_are_reported(copy):
    out = run(copy).stdout
    for habit in ("[1 freeze ]", "[2 seed   ]", "[3 hashes ]", "[4 numbers]", "[5 proof  ]", "[6 report ]"):
        assert habit in out


@pytest.mark.parametrize("name", ["PLAN.md", "hello.py", "report_template.md"])
def test_a_changed_frozen_file_stops_the_run_before_any_result(copy, name):
    with open(copy / name, "a", encoding="utf-8") as f:
        f.write("\n# changed after the freeze\n")
    out = run(copy)
    assert out.returncode == 1
    assert f"DEVIATION_FROM_FREEZE: CHANGED  {name}" in out.stdout
    assert not (copy / "results").exists()


def test_an_edited_lock_stops_the_run(copy):
    lock = copy / "freeze" / "FREEZE.json"
    lock.write_text(lock.read_text(encoding="utf-8").replace("20261214", "20261215"), encoding="utf-8")
    out = run(copy)
    assert out.returncode == 1 and "[3 hashes ] STOPPED" in out.stdout   # a new seed gives other bytes


def test_an_edited_fingerprint_stops_the_run(copy):
    sums = copy / "SHA256SUMS.txt"
    lines = sums.read_text(encoding="utf-8").splitlines()
    lines = [("0" * 64 + line[64:]) if line.endswith("results/report.md") else line for line in lines]
    sums.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = run(copy)
    assert out.returncode == 1 and "CHANGED  results/report.md" in out.stdout


def test_a_missing_checksum_file_is_said_plainly(copy):
    (copy / "SHA256SUMS.txt").unlink()
    out = run(copy)
    assert out.returncode == 1 and "SHA256SUMS.txt is missing" in out.stdout


def test_the_readme_shows_the_real_output(copy):
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    for line in run(copy).stdout.splitlines():
        if line.startswith("["):
            assert line in readme, line
