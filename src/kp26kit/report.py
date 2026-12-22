# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Reports whose every number is bound to a named output.

number_check() only screens values: a correct number from the wrong metric would pass it. Here, instead, a
report is written as a template in which each number is a named placeholder, and code fills it in:

    "Accuracy was {{acc:.1%}} on {{n_items:,}} items."      with facts {"acc": 0.8312, "n_items": 1234}
 -> "Accuracy was 83.1% on 1,234 items."                    plus a trace: which fact, value and format made each span

check_report() later confirms that every traced span still shows exactly its fact (so nobody edited a number
by hand after rendering), and reports any number in the text that no fact produced.
Format specs are Python's number formats (".2f", ".1%", ","), with an optional "abs|" prefix to show the size of
a change next to words such as "fell by". Fill characters are refused, because a fill such as "9>4" would show the
fact 5 as 9995, and so are widths and precisions above two digits.

A fact is a computed number. A text fact ("as expected") is allowed only if it contains no digit, so that a number
typed by hand can never enter a report as text.

The trace is a data file like any other: whoever can edit the report can edit its trace. check_report()
therefore refuses a trace that is not well formed (wrong types, a span outside the text, spans that overlap,
a span whose length is not that of the text it claims), and the report, its trace, the template and the facts
file belong in the project's freeze or checksum file, so that a matching pair cannot be swapped in later.
"""
from __future__ import annotations

import re
from decimal import Decimal
from numbers import Real
from typing import Iterable, Mapping

from .numcheck import _NUMBER

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][\w.]*)\s*(?::\s*([^}]*?))?\s*\}\}")


_SPEC = re.compile(r"[-+ ]?0?\d{0,2}[,_]?(?:\.\d{1,2})?[deEfFgG%]?")


def _fact_problem(value: object) -> str:
    """Why this value may not be shown as a fact, or "" if it may."""
    if isinstance(value, bool):
        return "it is true/false, not a number"
    if isinstance(value, (Real, Decimal)):
        return ""
    if isinstance(value, str):
        return "it is text that contains a digit; a number must be a number" if any(c.isnumeric() for c in value) else ""
    return f"it is {type(value).__name__}, not a number"


def _format(value, spec: str) -> str:
    size = spec.startswith("abs|")
    spec = spec[4:] if size else spec
    if not _SPEC.fullmatch(spec):
        raise ValueError(f"format {spec!r} is not allowed: use a plain number format such as .2f, .1% or ,")
    if isinstance(value, str):
        if size or spec:
            raise ValueError("a text fact takes no number format")
        return value
    value = abs(value) if size else value
    return format(value, spec) if spec else str(value)


def render(template: str, facts: Mapping[str, float]) -> tuple[str, list[dict]]:
    """Fill every {{name[:spec]}} from `facts`. Raises KeyError for a placeholder with no fact, TypeError for a fact
    that is not a number (or is text with a digit in it), and ValueError for a format that is not a number format."""
    out, trace, pos = [], [], 0
    length = 0
    for m in PLACEHOLDER.finditer(template):
        out.append(template[pos:m.start()])
        length += m.start() - pos
        name, spec = m.group(1), m.group(2) or ""
        if name not in facts:
            raise KeyError(f"no computed fact named {name!r}")
        why = _fact_problem(facts[name])
        if why:
            raise TypeError(f"fact {name!r} cannot be shown: {why}")
        shown = _format(facts[name], spec)
        trace.append({"fact": name, "spec": spec, "value": facts[name], "shown": shown,
                      "start": length, "end": length + len(shown)})
        out.append(shown)
        length += len(shown)
        pos = m.end()
    out.append(template[pos:])
    return "".join(out), trace


def _trace_problem(t: object, length: int) -> str:
    if not isinstance(t, dict):
        return "not an object"
    for key in ("fact", "spec", "shown"):
        if not isinstance(t.get(key), str):
            return f"{key} is missing or not text"
    s, e = t.get("start"), t.get("end")
    if not all(isinstance(x, int) and not isinstance(x, bool) for x in (s, e)):
        return "start and end must be whole numbers"
    if not 0 <= s <= e <= length:
        return f"span {s}..{e} is not inside the text"
    if e - s != len(t["shown"]):
        return "span length does not match the rendered text"
    return ""


def check_report(text: str, trace: Iterable[dict], facts: Mapping[str, float],
                 allowed: Iterable[str] = ()) -> list[str]:
    """Problems with a rendered report: edited spans, changed facts, and numbers no fact produced."""
    problems, spans = [], []
    trace = list(trace) if isinstance(trace, (list, tuple)) else None
    if trace is None:
        return ["BAD TRACE (not a list)"]
    for i, t in enumerate(trace):
        why = _trace_problem(t, len(text))
        if why:
            problems.append(f"BAD TRACE entry {i}: {why}")
    if problems:
        return problems
    ordered = sorted((t["start"], t["end"]) for t in trace)
    if any(a_end > b_start for (_, a_end), (b_start, _) in zip(ordered, ordered[1:])):
        return ["BAD TRACE (two entries cover the same text)"]
    for t in trace:
        s, e = t["start"], t["end"]
        spans.append((s, e))
        if t["fact"] not in facts:
            problems.append(f"UNKNOWN FACT {t['fact']}")
            continue
        why = _fact_problem(facts[t["fact"]])
        if why:
            problems.append(f"BAD FACT {t['fact']}: {why}")
            continue
        try:
            expected = _format(facts[t["fact"]], t["spec"])
        except (ValueError, OverflowError) as e:
            problems.append(f"BAD TRACE {t['fact']}: {e}")
            continue
        if text[s:e] != t["shown"]:
            problems.append(f"EDITED   {t['fact']}: text shows {text[s:e]!r}, rendered {t['shown']!r}")
        elif expected != t["shown"]:
            problems.append(f"STALE    {t['fact']}: fact now gives {expected!r}, report shows {t['shown']!r}")
    ok = {a.strip() for a in allowed}
    for m in _NUMBER.finditer(text):
        if any(s <= m.start() and m.end() <= e for s, e in spans):
            continue
        tok = m.group(0)
        if tok in ok or tok.rstrip("%") in ok:
            continue
        problems.append(f"UNTRACED {tok}")
    return problems
