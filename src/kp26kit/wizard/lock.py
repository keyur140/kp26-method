# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard lock`: freeze the plan and code. This is the kp26kit core at work; no AI is involved anywhere here.

lock() sets the freeze date and master seed in study.yaml, marks PLAN.md as frozen, and then calls
kp26kit.freeze() on PLAN.md, study.yaml and everything under the watched folders (src/ and tests/ by default).
It refuses to run if a lock already exists: a second freeze is a new version with a DEVIATIONS.md entry,
which is a decision for a person, not a default.
"""
from __future__ import annotations

import datetime as _dt
import re
from pathlib import Path

from ..freeze import freeze
from ..seeds import master_seed_from_date
from .advise import LOCK
from .study import read_study

_STATUS = re.compile(r"(?m)^\*\*Status: DRAFT \(not frozen\)\.\*\*.*$")


class LockRefused(RuntimeError):
    """The freeze was not made, and nothing was changed."""


def _set_key(text: str, key: str, value: str) -> str:
    new, n = re.subn(rf"(?m)^{re.escape(key)}:.*$", f"{key}: {value}", text)
    return new if n else text.rstrip("\n") + f"\n{key}: {value}\n"


def lock(root: str | Path, date: str | None = None, label: str | None = None) -> dict:
    """Freeze the project on `date` (YYYY-MM-DD, default: today). Returns the lock data, including merkle_root."""
    root = Path(root)
    if (root / LOCK).exists():
        raise LockRefused(f"{LOCK} already exists. A freeze is never silently replaced: record the change in "
                          f"DEVIATIONS.md and release a new version with a new lock.")
    for need in ("PLAN.md", "study.yaml"):
        if not (root / need).is_file():
            raise LockRefused(f"{need} is missing. Run: python -m kp26kit wizard init")
    study = read_study(root / "study.yaml")
    date = date or study.get("freeze_date") or _dt.date.today().isoformat()
    _dt.date.fromisoformat(date)
    master = master_seed_from_date(date)
    if master == study.get("dev_seed"):
        raise LockRefused("the master seed would equal the development seed (two-seed rule)")
    text = (root / "study.yaml").read_text(encoding="utf-8")
    for key, value in (("freeze_date", f'"{date}"'), ("master_seed", str(master)), ("status", "frozen")):
        text = _set_key(text, key, value)
    (root / "study.yaml").write_text(text, encoding="utf-8", newline="\n")
    plan = (root / "PLAN.md").read_text(encoding="utf-8")
    plan = _STATUS.sub(f"**Status: FROZEN on {date}.** Master seed `{master}`. Any change after this is a deviation "
                       f"and goes in `DEVIATIONS.md`.", plan)
    plan = re.sub(r"(?m)^- \*\*Master seed:\*\* set on the day of the freeze.*$",
                  f"- **Master seed:** `{master}` (the freeze date {date})", plan)
    (root / "PLAN.md").write_text(plan, encoding="utf-8", newline="\n")
    paths = [p for p in (study.get("frozen_paths") or ["PLAN.md", "study.yaml"]) if (root / p).is_file()]
    watch = study.get("watch") or ["src/*", "tests/*"]
    return freeze(root, paths, LOCK, label or f"{study.get('name', 'study')} v{study.get('version', '0.1.0')}",
                  date, master, watch=watch)
