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

from .paths import UnsafePath, is_sha256, safe_name, safe_path

CHUNK = 1 << 20


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def tracked_files(root: str | Path, exclude: Iterable[str] = (), include_links: bool = False) -> list[str]:
    """Files git tracks under root (or every file if root is not a git checkout), minus exclude globs.

    include_links=True also names symbolic links whose target is missing; packaging uses it so that such a link
    is refused out loud instead of being left out quietly."""
    root = Path(root)
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True)
        names = [n for n in out.stdout.decode("utf-8").split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if (p.is_file() or (include_links and p.is_symlink())) and ".git" not in p.relative_to(root).parts]
    pats = list(exclude)
    return sorted(n for n in names if not any(fnmatch.fnmatchcase(n, p) for p in pats)
                  and ((root / n).is_file() or (include_links and (root / n).is_symlink())))


def real_files(root: str | Path, names: Iterable[str]) -> list[tuple[str, Path]]:
    """(name, path) for each name, for building a package. Raises UnsafePath for a name that is not a plain path
    inside root or that is, or passes through, a symbolic link: a package holds real files only, so a link can
    never pull a file from outside the project into it."""
    return [(n, safe_path(root, n, no_symlinks=True)) for n in names]


def write_sums(root: str | Path, out: str = "SHA256SUMS.txt", files: Iterable[str] | None = None,
               exclude: Iterable[str] = ()) -> dict[str, str]:
    """Fingerprint files (default: every tracked file except the checksum file itself) and write `out`, a name
    inside `root`."""
    root = Path(root)
    target = safe_path(root, out)
    names = sorted(files) if files is not None else tracked_files(root, [out, *exclude])
    sums = {n: sha256_file(safe_path(root, n)) for n in names if n != out}
    target.write_text("".join(f"{h}  {n}\n" for n, h in sums.items()), encoding="utf-8", newline="\n")
    return sums


class BadSums(ValueError):
    """A checksum file with a line that is not "<64 hex>  <plain relative path>", or with a path listed twice."""


def read_sums(path: str | Path) -> dict[str, str]:
    """Read a sha256sum-format file. A damaged line raises BadSums: a list that cannot be read is never "verified"."""
    sums: dict[str, str] = {}
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").split("\n"), 1):
        line = line.rstrip("\r")
        if not line.strip():
            continue
        # sha256sum writes the digest, a space, then a space or "*", then the name exactly as it is (spaces included).
        digest, sep, name = line[:64].lower(), line[64:66], line[66:]
        if not is_sha256(digest) or sep not in ("  ", " *") or not name:
            raise BadSums(f"line {n} is not '<sha256>  <path>'")
        try:
            safe_name(name)
        except UnsafePath as e:
            raise BadSums(f"line {n}: {e}") from None
        if name in sums:
            raise BadSums(f"line {n}: {name!r} is listed twice")
        sums[name] = digest
    return sums


def verify_sums(root: str | Path, sums_file: str = "SHA256SUMS.txt", strict: bool = False,
                exclude: Iterable[str] = ()) -> list[str]:
    """Return a list of problems; an empty list means every fingerprint matches.

    strict=True also reports tracked files that are missing from the checksum file.
    """
    root = Path(root)
    problems = []
    try:
        listed = read_sums(root / sums_file)
    except BadSums as e:
        return [f"BAD CHECKSUM FILE ({e})"]
    if not listed:
        return ["BAD CHECKSUM FILE (it lists no files)"]
    for name, digest in listed.items():
        try:
            p = safe_path(root, name)
        except UnsafePath as e:
            problems.append(f"UNSAFE PATH {e}")
            continue
        if not p.is_file():
            problems.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            problems.append(f"CHANGED  {name}")
    if strict:
        for name in tracked_files(root, [sums_file, *exclude]):
            if name not in listed:
                problems.append(f"UNLISTED {name}")
    return problems


def _digest_bytes(hex_digest: object) -> bytes:
    if not is_sha256(hex_digest):
        raise ValueError(f"not a SHA-256 digest (64 lower-case hexadecimal characters): {hex_digest!r}")
    return bytes.fromhex(hex_digest)


def merkle_root(hex_digests: Iterable[str]) -> str:
    """Combine SHA-256 hex digests (already in the agreed order) into one Merkle root."""
    level = [_digest_bytes(h) for h in hex_digests]
    if not level:
        return hashlib.sha256(b"").hexdigest()
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def _leaf(path: str, hex_digest: str) -> bytes:
    if not isinstance(path, str) or not path or "\x00" in path:
        raise ValueError(f"not a usable path for a Merkle leaf: {path!r}")
    return hashlib.sha256(b"\x00" + path.encode("utf-8") + b"\x00" + _digest_bytes(hex_digest)).digest()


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
