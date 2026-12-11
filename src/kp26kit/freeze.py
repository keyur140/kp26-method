# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Freeze a study plan and check it before every confirmatory run.

A lock file is JSON: {"kp26kit_lock": 1, "label": ..., "frozen_on": "YYYY-MM-DD", "master_seed": ...,
"files": {path: sha256}, "merkle_root": ...}. It holds no wall-clock time, so freezing the same files with
the same label and date always writes the same bytes.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .hashing import merkle_root, sha256_file

MATCHES = "MATCHES_FREEZE"
DEVIATION = "DEVIATION_FROM_FREEZE"


class FreezeBroken(RuntimeError):
    """Raised by require_freeze when the frozen files have changed."""


def freeze(root: str | Path, paths: Iterable[str], lock: str, label: str, frozen_on: str,
           master_seed: int | None = None) -> dict:
    root = Path(root)
    files = {p: sha256_file(root / p) for p in sorted(set(paths))}
    data = {"kp26kit_lock": 1, "label": label, "frozen_on": frozen_on, "master_seed": master_seed,
            "files": files, "merkle_root": merkle_root(files.values())}
    out = root / lock
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return data


def status(root: str | Path, lock: str) -> tuple[str, list[str]]:
    """Return (MATCHES_FREEZE, []) or (DEVIATION_FROM_FREEZE, [what changed])."""
    root = Path(root)
    data = json.loads((root / lock).read_text(encoding="utf-8"))
    changes = []
    for name, digest in sorted(data["files"].items()):
        p = root / name
        if not p.is_file():
            changes.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            changes.append(f"CHANGED  {name}")
    if merkle_root(data["files"][k] for k in sorted(data["files"])) != data["merkle_root"]:
        changes.append("LOCK FILE EDITED (merkle_root does not match its own file list)")
    return (DEVIATION if changes else MATCHES), changes


def require_freeze(root: str | Path, lock: str) -> None:
    """Call at the top of every confirmatory command: refuses to continue if the freeze is broken."""
    state, changes = status(root, lock)
    if state != MATCHES:
        raise FreezeBroken(f"{DEVIATION}: " + "; ".join(changes))
