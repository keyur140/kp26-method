# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Guards that stop two common ways a result can look better than it is (the pattern used in MEWS).

future_leak_check  Change every input value after a cut-off by a large factor and confirm that no feature
                   at or before the cut-off changes. If one does, the pipeline can see the future.
blind_terms        Find forbidden terms (names, codes, years, month names...) in a prompt for an AI model.
                   A model that has read about real history must reason from the facts it is given, not
                   "remember" the answer, so identifying terms are removed before it is asked.
"""
from __future__ import annotations

import math
import re
from typing import Callable, Hashable, Iterable, Mapping, Sequence

MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september",
          "october", "november", "december")


def future_leak_check(build: Callable[[Sequence[Mapping]], Mapping[Hashable, float]],
                      rows: Sequence[Mapping], time_key: str, cutoff, value_keys: Iterable[str],
                      feature_time: Callable[[Hashable], object], factor: float = 50.0) -> list:
    """Return the feature keys (at or before `cutoff`) whose value changes when later data is changed.

    build(rows) -> {feature_key: value}; feature_time(feature_key) -> the time that feature belongs to.
    An empty list means no leak was found.
    """
    keys = list(value_keys)
    base = build(rows)
    changed_rows = [dict(r, **{k: r[k] * factor for k in keys if isinstance(r.get(k), (int, float))})
                    if r[time_key] > cutoff else dict(r) for r in rows]
    after = build(changed_rows)
    leaks = []
    for fk, v in base.items():
        if feature_time(fk) <= cutoff:
            w = after.get(fk)
            same = (w == v) or (isinstance(v, float) and isinstance(w, float) and
                                (math.isclose(v, w, rel_tol=1e-12, abs_tol=1e-12) or (math.isnan(v) and math.isnan(w))))
            if not same:
                leaks.append(fk)
    return leaks


def blind_terms(text: str, forbidden: Iterable[str], years: bool = True, months: bool = True) -> list[str]:
    """Return every forbidden term found in `text` (whole words, case-insensitive). Empty means blinded."""
    found = []
    low = text.lower()
    for term in forbidden:
        if re.search(r"(?<![\w])" + re.escape(term.lower()) + r"(?![\w])", low):
            found.append(term)
    if years:
        found += re.findall(r"(?<!\d)(?:1[6-9]|20)\d{2}(?!\d)", text)
    if months:
        found += [m for m in MONTHS if re.search(r"\b" + m + r"\b", low)]
    return found
