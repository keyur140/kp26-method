# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""ORCID iD checks. An ORCID iD is 16 characters in four groups; the last one is a check character
(ISO 7064 MOD 11-2), so a mistyped iD can be caught without asking ORCID.

ORCID has no public way for a person's script to add works to their own record (that needs ORCID member
credentials). So the Wizard checks the iD, puts it in CITATION.cff and .zenodo.json, and gives the steps to
connect DataCite and add works by DOI, which is how Zenodo and OSF records reach an ORCID record.
"""
from __future__ import annotations

import re

_FORM = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")


def normalise(orcid: str) -> str:
    """Accept '0009-0008-5261-043X' or 'https://orcid.org/0009-0008-5261-043X'; return the bare iD."""
    return re.sub(r"^https?://(?:www\.)?orcid\.org/", "", orcid.strip()).upper()


def check_character(first15: str) -> str:
    total = 0
    for ch in first15:
        total = (total + int(ch)) * 2
    result = (12 - total % 11) % 11
    return "X" if result == 10 else str(result)


def orcid_problem(orcid: str) -> str:
    """Return '' if the iD is well formed and its check character is right, else a plain reason."""
    bare = normalise(orcid)
    if not _FORM.match(bare):
        return "an ORCID iD looks like 0000-0002-1825-0097 (four groups of four, last character a digit or X)"
    digits = bare.replace("-", "")
    want = check_character(digits[:15])
    if digits[15] != want:
        return f"the check character should be {want}, not {digits[15]}: one of the digits is mistyped"
    return ""


def is_valid(orcid: str) -> bool:
    return orcid_problem(orcid) == ""
