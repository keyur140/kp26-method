# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Number checker: every number in a report must be one the code computed.

A number written in the text is accepted when, for some computed value v:
  rounding     it is v rounded to the decimal places the text shows (0.8312 -> 0.83)
  percentage   a number followed by % equals 100 x v at that rounding (0.8312 -> 83.1%)
  significant  a whole number equals v rounded to 1, 2 or 3 significant figures (4,873 -> 4,900 or 5,000)
  direction    its size equals |v| and a direction word comes just before it ("fell by 12%" for -12)
  scientific   a number written as 1.2e-3 equals v rounded to the significant figures the text shows
Anything else is returned as unverified. (The significant-figure and direction rules follow MEWS.)
Scientific notation is read as one number: "1e3" is 1000, never the number 1 followed by stray letters.
A decimal without its leading zero is a number too: ".5" is read as 0.5.
"""
from __future__ import annotations

import math
import re
from typing import Iterable

_EXP = r"(?:[eE][-+−]?\d+(?!\w)(?!\.\d))?"
_NUMBER = re.compile(r"(?<![\w.])[-+−]?\d{1,3}(?:,\d{3})+(?:\.\d+)?" + _EXP + r"%?"
                     r"|(?<![\w.])[-+−]?\d+(?:\.\d+)?" + _EXP + r"%?"
                     r"|(?<![\w.])[-+−]?\.\d+" + _EXP + r"%?")


_DIRECTION = re.compile(r"\b(fell|fall|falls|dropped|drop|down|decreased?|declined?|lower|less|rose|rise|rises|"
                        r"up|increased?|grew|higher|more|gained?|lost)\b[^.\d]{0,20}$", re.I)


def _sig(v: float, n: int) -> float:
    if v == 0:
        return 0.0
    return round(v, -int(math.floor(math.log10(abs(v)))) + (n - 1))


def _matches(token: str, computed: list[float], directed: bool = False) -> bool:
    t = token.replace("−", "-").replace(",", "")
    pct = t.endswith("%")
    t = t.rstrip("%")
    mantissa, _, exponent = t.lower().partition("e")
    decimals = len(mantissa.split(".")[1]) if "." in mantissa else 0
    shown = float(t)
    if exponent:
        figures = len(mantissa.lstrip("+-").replace(".", "").lstrip("0")) or 1
        for value in computed:
            for b in ([value, abs(value)] if directed else [value]):
                for v in ((b, b * 100) if pct else (b,)):
                    if math.isclose(_sig(v, figures), shown, rel_tol=1e-9, abs_tol=0.0) or (v == 0 and shown == 0):
                        return True
        return False
    for value in computed:
        bases = [value, abs(value)] if directed else [value]
        for b in bases:
            for v in ((b, b * 100) if pct else (b,)):
                if math.isclose(round(v, decimals), shown, abs_tol=10 ** -(decimals + 6)):
                    return True
                if decimals == 0 and shown != 0 and any(math.isclose(_sig(v, n), shown) for n in (1, 2, 3)):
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
        directed = bool(_DIRECTION.search(text[max(0, m.start() - 40):m.start()]))
        if not _matches(tok, values, directed):
            bad.append(tok)
    return bad
