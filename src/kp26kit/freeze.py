# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Freeze a study plan and check it before every confirmatory run.

A lock file (version 2) is JSON: {"kp26kit_lock": 2, "label", "frozen_on": "YYYY-MM-DD", "master_seed",
"files": {path: sha256}, "watch": [glob, ...], "merkle_rule": "kp26-v2", "merkle_root"}. It holds no
wall-clock time, so freezing the same files with the same label and date always writes the same bytes.

`watch` lists the folders or patterns the freeze covers. status() reports any file that now matches them but
was not frozen (ADDED), so a script or config added after registration cannot slip in unnoticed.

A lock file cannot vouch for itself: whoever can change a file can also rewrite the lock. Its merkle_root
must therefore also be recorded somewhere the author cannot change later, such as an OSF registration, a
Zenodo record or a signed release attestation. status() checks the files against the lock; comparing the
lock's root with that outside record is what makes the check trustworthy.

A lock file is read as data from outside. status() fails closed: a lock that is not valid JSON, has an unknown
version or Merkle rule, lists no files, or names a file outside the project (.., an absolute path, a link that
leads out) gives DEVIATION_FROM_FREEZE with the reason, never a match. Rule "kp26-v1" is accepted only for
version 1 locks; an unknown rule is never read as an older one.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Iterable

import fnmatch

from .hashing import merkle_root, merkle_root_paths, sha256_file
from .paths import UnsafePath, is_sha256, safe_name, safe_path

MATCHES = "MATCHES_FREEZE"
DEVIATION = "DEVIATION_FROM_FREEZE"


class FreezeBroken(RuntimeError):
    """Raised by require_freeze when the frozen files have changed."""


LOCK_VERSIONS = {1: ("kp26-v1",), 2: ("kp26-v2",)}     # lock version -> the Merkle rules it may use


def lock_problems(data: object) -> list[str]:
    """Problems with the shape of a lock, before any file is opened. Empty means well formed."""
    if not isinstance(data, dict):
        return ["not a JSON object"]
    version = data.get("kp26kit_lock")                    # version 1 locks (v1.0.0) carry no merkle_rule: it is kp26-v1
    if isinstance(version, bool) or version not in LOCK_VERSIONS:
        return [f"unsupported lock version {version!r} (this kp26kit reads {sorted(LOCK_VERSIONS)})"]
    problems = []
    rule = data.get("merkle_rule", "kp26-v1")
    if rule not in LOCK_VERSIONS[version]:
        problems.append(f"unsupported merkle_rule {rule!r} for lock version {version}")
    files = data.get("files")
    if not isinstance(files, dict) or not files:
        return problems + ["it lists no files"]
    for name, digest in files.items():
        try:
            safe_name(name)
        except UnsafePath as e:
            problems.append(f"unsafe path ({e})")
            continue
        if not is_sha256(digest):
            problems.append(f"bad digest for {name}")
    if not is_sha256(data.get("merkle_root")):
        problems.append("merkle_root is not 64 lower-case hexadecimal characters")
    watch = data.get("watch", [])
    if not isinstance(watch, list) or not all(isinstance(w, str) and w for w in watch):
        problems.append("watch is not a list of patterns")
    return problems


SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}


def _watched(root: Path, watch: Iterable[str], lock: str) -> list[str]:
    """Every file on disk (tracked or not) matching a watch pattern. Patterns use fnmatch: `*` also crosses
    folders, so "src/*" covers everything under src/. Caches and build metadata (__pycache__, .git, *.egg-info, ...) are ignored."""
    pats = list(watch)
    if not pats:
        return []
    out = []
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if p.is_file() and not (SKIP_PARTS & set(rel.parts)) and not any(x.endswith(".egg-info") for x in rel.parts):
            name = rel.as_posix()
            if name != lock and any(fnmatch.fnmatchcase(name, pat) for pat in pats):
                out.append(name)
    return sorted(out)


def freeze(root: str | Path, paths: Iterable[str], lock: str, label: str, frozen_on: str,
           master_seed: int | None = None, watch: Iterable[str] = ()) -> dict:
    """Freeze `paths` plus every file matching a `watch` pattern; later additions under `watch` are reported.

    `lock` is a name inside `root`, `frozen_on` a real date written YYYY-MM-DD, and `master_seed` a whole number or
    None. Anything else is refused before a file is written."""
    root = Path(root)
    out = safe_path(root, lock)
    if not isinstance(label, str) or not label.strip():
        raise ValueError("a freeze needs a label")
    if not isinstance(frozen_on, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", frozen_on):
        raise ValueError(f"the freeze date must be written YYYY-MM-DD, not {frozen_on!r}")
    datetime.date.fromisoformat(frozen_on)                            # ValueError: not a day in the calendar
    if master_seed is not None and (isinstance(master_seed, bool) or not isinstance(master_seed, int)):
        raise ValueError(f"the master seed must be a whole number, not {master_seed!r}")
    watch = sorted(set(watch))
    names = sorted(set(paths) | set(_watched(root, watch, lock)))
    if not names:
        raise ValueError("nothing to freeze: no file was named and no file matches the watch patterns")
    files = {p: sha256_file(safe_path(root, p)) for p in names}      # UnsafePath: a name outside the project
    data = {"kp26kit_lock": 2, "label": label, "frozen_on": frozen_on, "master_seed": master_seed,
            "files": files, "watch": watch, "merkle_rule": "kp26-v2", "merkle_root": merkle_root_paths(files)}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return data


def status(root: str | Path, lock: str) -> tuple[str, list[str]]:
    """Return (MATCHES_FREEZE, []) or (DEVIATION_FROM_FREEZE, [what changed])."""
    root = Path(root)
    try:
        data = json.loads((root / lock).read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        return DEVIATION, [f"LOCK INVALID (not readable JSON: {e})"]
    bad = lock_problems(data)
    if bad:
        return DEVIATION, [f"LOCK INVALID ({b})" for b in bad]
    changes = []
    for name, digest in sorted(data["files"].items()):
        try:
            p = safe_path(root, name)
        except UnsafePath as e:
            changes.append(f"UNSAFE PATH {e}")
            continue
        if not p.is_file():
            changes.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            changes.append(f"CHANGED  {name}")
    for name in _watched(root, data.get("watch", []), lock):
        if name not in data["files"]:
            changes.append(f"ADDED    {name}")
    files = data["files"]
    rule = data.get("merkle_rule", "kp26-v1")
    expected = merkle_root_paths(files) if rule == "kp26-v2" else merkle_root(files[k] for k in sorted(files))
    if expected != data["merkle_root"]:
        changes.append("LOCK FILE EDITED (merkle_root does not match its own file list)")
    return (DEVIATION if changes else MATCHES), changes


def require_freeze(root: str | Path, lock: str) -> None:
    """Call at the top of every confirmatory command: refuses to continue if the freeze is broken."""
    state, changes = status(root, lock)
    if state != MATCHES:
        raise FreezeBroken(f"{DEVIATION}: " + "; ".join(changes))
