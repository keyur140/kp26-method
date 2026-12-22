# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Freeze the method text for a version and refresh SHA256SUMS.txt.

usage: python tools/refreeze.py VERSION DATE      e.g. python tools/refreeze.py 1.0.0 2026-12-11
Run this for a released version with a CHANGELOG entry: the freeze in that release's tag is the record of its text.
Between releases, a fix on main is frozen as VERSION+fixes, so nobody can take main for the released files.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kp26kit import freeze, master_seed_from_date, write_sums  # noqa: E402

METHOD_TEXT = ["METHOD.md", "ANY_PROJECT.md", "SEED_STANDARD.md", "CHECKLIST.md"]

if __name__ == "__main__":
    version, date = sys.argv[1], sys.argv[2]
    d = freeze(ROOT, METHOD_TEXT, "freeze/FREEZE.json", f"KP26 Method v{version}", date,
               master_seed_from_date(date), watch=["src/*"])
    print(f"froze {len(d['files'])} files, merkle_root {d['merkle_root']}")
    print(f"SHA256SUMS.txt: {len(write_sums(ROOT))} files")
