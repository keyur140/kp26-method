# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""SHA-256 fingerprints, checksum files and Merkle roots.

Checksum files use the `sha256sum` text format ("<64 hex>  <path>"), so anyone can check them with
`sha256sum -c SHA256SUMS.txt` as well as with `python -m kp26kit verify`.

Two Merkle rules:

merkle_root_paths (rule "kp26-v2", the default from v1.1.0): each leaf binds a file's relative path to its
  digest, and leaves and inner nodes are domain-separated as in RFC 6962 (Certificate Transparency):
      leaf = SHA-256(0x00 || utf8(path) || 0x00 || digest)      node = SHA-256(0x01 || left || right)
  Leaves are in sorted path order. The tree splits at the largest power of two below n (RFC 6962), so no node
  is ever duplicated. Renaming, adding, removing or reordering a file changes the root. The root of no files
  is SHA-256 of the empty string.

merkle_root (rule "kp26-v1", kept so v1.0.0 lock files still verify): leaves are the raw digests in sorted
  path order, pairs are hashed level by level, and an odd last node is paired with itself. It does not bind
  paths and duplicates odd nodes, so a renamed file can keep the same root. Use it only to check old records.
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


def _leaf(path: str, hex_digest: str) -> bytes:
    return hashlib.sha256(b"\x00" + path.encode("utf-8") + b"\x00" + bytes.fromhex(hex_digest)).digest()


def _mth(leaves: list[bytes]) -> bytes:
    if len(leaves) == 1:
        return leaves[0]
    k = 1
    while k * 2 < len(leaves):
        k *= 2
    return hashlib.sha256(b"\x01" + _mth(leaves[:k]) + _mth(leaves[k:])).digest()


def merkle_root_paths(files: dict[str, str]) -> str:
    """Path-bound, domain-separated Merkle root (rule kp26-v2) of {relative path: sha256 hex}."""
    if not files:
        return hashlib.sha256(b"").hexdigest()
    return _mth([_leaf(p, files[p]) for p in sorted(files)]).hex()
