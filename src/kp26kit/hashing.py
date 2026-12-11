# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""SHA-256 fingerprints, checksum files and Merkle roots.

Checksum files use the `sha256sum` text format ("<64 hex>  <path>"), so anyone can check them with
`sha256sum -c SHA256SUMS.txt` as well as with `python -m kp26kit verify`.

Merkle root rule: leaves are the raw 32-byte SHA-256 digests of the files, in the order of their sorted
relative paths. Each level hashes the concatenation of neighbouring pairs; an odd last node is paired with
itself. The root of a single leaf is that leaf. The root of no files is SHA-256 of the empty string.
"""
from __future__ import annotations

import fnmatch
import hashlib
import subprocess
from pathlib import Path
from typing import Iterable

CHUNK = 1 << 20


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def tracked_files(root: str | Path, exclude: Iterable[str] = ()) -> list[str]:
    """Files git tracks under root (or every file if root is not a git checkout), minus exclude globs."""
    root = Path(root)
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True)
        names = [n for n in out.stdout.decode("utf-8").split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(root).parts]
    pats = list(exclude)
    return sorted(n for n in names if not any(fnmatch.fnmatch(n, p) for p in pats) and (root / n).is_file())


def write_sums(root: str | Path, out: str = "SHA256SUMS.txt", files: Iterable[str] | None = None,
               exclude: Iterable[str] = ()) -> dict[str, str]:
    """Fingerprint files (default: every tracked file except the checksum file itself) and write `out`."""
    root = Path(root)
    names = sorted(files) if files is not None else tracked_files(root, [out, *exclude])
    sums = {n: sha256_file(root / n) for n in names if n != out}
    (root / out).write_text("".join(f"{h}  {n}\n" for n, h in sums.items()), encoding="utf-8", newline="\n")
    return sums


def read_sums(path: str | Path) -> dict[str, str]:
    sums = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.lstrip("*").strip()] = digest.lower()
    return sums


def verify_sums(root: str | Path, sums_file: str = "SHA256SUMS.txt", strict: bool = False,
                exclude: Iterable[str] = ()) -> list[str]:
    """Return a list of problems; an empty list means every fingerprint matches.

    strict=True also reports tracked files that are missing from the checksum file.
    """
    root = Path(root)
    problems = []
    listed = read_sums(root / sums_file)
    for name, digest in listed.items():
        p = root / name
        if not p.is_file():
            problems.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            problems.append(f"CHANGED  {name}")
    if strict:
        for name in tracked_files(root, [sums_file, *exclude]):
            if name not in listed:
                problems.append(f"UNLISTED {name}")
    return problems


def merkle_root(hex_digests: Iterable[str]) -> str:
    """Combine SHA-256 hex digests (already in the agreed order) into one Merkle root."""
    level = [bytes.fromhex(h) for h in hex_digests]
    if not level:
        return hashlib.sha256(b"").hexdigest()
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()
