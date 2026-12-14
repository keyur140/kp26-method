# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Read and write study.yaml with the standard library.

Python has no built-in YAML reader, so the Wizard writes a small, strict subset and reads back exactly that:

    key: value            strings, whole numbers, decimals, true / false, null
    key: "quoted string"  quotes are used whenever a plain value could be misread
    key:                  a list of plain values
      - item
      - item

No nesting, no anchors, no multi-line strings. Comments (# ...) on their own line are ignored.
Anything outside this subset raises StudyError instead of being guessed at.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

_KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_\-]*):(?:\s+(.*))?$")
_PLAIN = re.compile(r"^[A-Za-z][A-Za-z0-9 _\-./()]*$")


class StudyError(ValueError):
    """study.yaml is not in the simple form the Wizard writes."""


def _scalar(text: str):
    text = text.strip()
    if text.startswith('"'):
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise StudyError(f"bad quoted value: {text}") from e
    if text in ("null", "~", ""):
        return None
    if text in ("true", "false"):
        return text == "true"
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if re.fullmatch(r"-?\d+\.\d+", text):
        return float(text)
    return text


def _emit(value) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    s = str(value)
    if _PLAIN.match(s) and s not in ("true", "false", "null") and not s.endswith(" "):
        return s
    return json.dumps(s, ensure_ascii=False)


def dump_study(data: dict, header: str = "") -> str:
    lines = [f"# {h}" for h in header.splitlines()] if header else []
    for k, v in data.items():
        if isinstance(v, (list, tuple)):
            lines.append(f"{k}:")
            lines += [f"  - {_emit(x)}" for x in v]
        else:
            lines.append(f"{k}: {_emit(v)}")
    return "\n".join(lines) + "\n"


def parse_study(text: str) -> dict:
    out: dict = {}
    current = None
    for n, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("  - "):
            if current is None or not isinstance(out[current], list):
                raise StudyError(f"line {n}: list item without a list key")
            out[current].append(_scalar(raw[4:]))
            continue
        m = _KEY.match(raw)
        if not m:
            raise StudyError(f"line {n}: expected 'key: value', got {raw!r}")
        current = m.group(1)
        out[current] = [] if m.group(2) is None else _scalar(m.group(2))
    return out


def read_study(path: str | Path) -> dict:
    return parse_study(Path(path).read_text(encoding="utf-8"))


def write_study(path: str | Path, data: dict, header: str = "") -> None:
    Path(path).write_text(dump_study(data, header), encoding="utf-8", newline="\n")
