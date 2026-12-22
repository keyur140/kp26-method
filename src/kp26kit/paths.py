# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""One place that decides whether a file name may be used inside a project folder.

Every module that turns a name from a lock file, a checksum file, a release manifest or a command line into a
path goes through here, so a hostile or damaged list cannot make kp26kit read or write outside the project.

safe_name(name)        the name itself must be a plain relative path: a non-empty string in POSIX form with no
                       "..", no ".", no empty part, no leading "/", no drive letter, no backslash, no control
                       character. Returns it unchanged, or raises UnsafePath.
safe_path(root, name)  safe_name, and the file it leads to (after following symbolic links) must still be inside
                       root. With no_symlinks=True any symbolic link on the way is refused, even one that points
                       inside the project: packaging uses this, so a package holds only real files.
is_sha256(text)        True for exactly 64 lower-case hexadecimal characters.

On Windows, safe_name also refuses names that Windows reads as something else: a device (CON, NUL, COM1), a part
ending in a dot or a space (Windows drops it), and any ":" (a hidden second stream of another file).

Honest limit: these checks look at the path at one moment. A program that can swap a file for a link between
the check and the read (a race) is not stopped here; run kp26kit on folders that other programs are not rewriting.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

_SHA256 = re.compile(r"[0-9a-f]{64}")
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_ON_WINDOWS = os.name == "nt"
_DEVICE = re.compile(r"(?:con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])(?:\..*)?", re.I)


class UnsafePath(ValueError):
    """A file name that is not a plain path inside the project folder."""


def is_sha256(text: object) -> bool:
    return isinstance(text, str) and _SHA256.fullmatch(text) is not None


def safe_name(name: object) -> str:
    if not isinstance(name, str) or not name:
        raise UnsafePath(f"not a file name: {name!r}")
    if _CONTROL.search(name):
        raise UnsafePath(f"control character in file name: {name!r}")
    if "\\" in name:
        raise UnsafePath(f"backslash in file name (use /): {name!r}")
    if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        raise UnsafePath(f"absolute path: {name!r}")
    parts = name.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise UnsafePath(f"path is not in plain form (.., . or an empty part): {name!r}")
    if _ON_WINDOWS and any(":" in p or p[-1] in ". " or _DEVICE.fullmatch(p) for p in parts):
        raise UnsafePath(f"Windows would read this name as something else: {name!r}")
    return name


def safe_path(root: str | Path, name: object, no_symlinks: bool = False) -> Path:
    """Return root/name as a path that is proven to stay inside root, or raise UnsafePath."""
    name = safe_name(name)
    base = Path(root).resolve()
    target = base / name
    if no_symlinks:
        step = base
        for part in name.split("/"):
            step = step / part
            if step.is_symlink():
                raise UnsafePath(f"symbolic link: {name!r}")
    try:
        target.resolve().relative_to(base)
    except ValueError:
        raise UnsafePath(f"leads outside the project folder: {name!r}") from None
    return target
