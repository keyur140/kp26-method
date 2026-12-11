# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Number checker: every number in a report must be one the code computed.

A number written in the text is accepted when it equals a computed value rounded to the number of decimal
places the text shows (so 0.8312 may be written 0.83 or 83.1%). Anything else is returned as unverified.
"""
from __future__ import annotations

import math
import re
from typing import Iterable

_NUMBER = re.compile(r"(?<![\w.])[-+−]?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|(?<![\w.])[-+−]?\d+(?:\.\d+)?%?")


def _matches(token: str, computed: list[float]) -> bool:
    t = token.replace("−", "-").replace(",", "")
    pct = t.endswith("%")
    t = t.rstrip("%")
    decimals = len(t.split(".")[1]) if "." in t else 0
    shown = float(t)
    for value in computed:
        for v in ((value, value * 100) if pct else (value,)):
            if math.isclose(round(v, decimals), shown, abs_tol=10 ** -(decimals + 6)):
                return True
    return False


def number_check(text: str, computed: Iterable[float], allowed: Iterable[str] = ()) -> list[str]:
    """Return the numbers in `text` that are neither computed values nor explicitly allowed literals.

    `allowed` lists literal tokens that are not results (for example "2026" or "95" in "95% interval").
    """
    values = [float(v) for v in computed]
    ok = {a.strip() for a in allowed}
    bad = []
    for m in _NUMBER.finditer(text):
        tok = m.group(0)
        if tok in ok or tok.lstrip("+-−") in ok or tok.rstrip("%") in ok:
            continue
        if not _matches(tok, values):
            bad.append(tok)
    return bad
