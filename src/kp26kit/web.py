# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Fingerprints for edge-first, offline web apps (PWAs).

sri()               Subresource Integrity value for a file, e.g. "sha384-...", for <script integrity="...">.
release_manifest()  The update list of an offline app: every file with its SHA-256, and one digest over the sorted
                    "path sha256\n" lines. An installed app downloads a new version next to the old one, checks every
                    file and the digest (and a signature over "version\ndigest", if the release is signed), and only
                    then switches; otherwise the old version stays. This is the rule Vidya Open uses.
precache_manifest() A list of {"url", "revision"} entries (the format Workbox's precacheAndRoute accepts):
                    revision is the file's SHA-256, so the service worker re-downloads a file only when its
                    bytes change, and the whole offline bundle can be checked with one Merkle root.
"""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Iterable

from .hashing import merkle_root, sha256_file


def sri(path: str | Path, algorithm: str = "sha384") -> str:
    if algorithm not in ("sha256", "sha384", "sha512"):
        raise ValueError("SRI allows sha256, sha384 or sha512")
    digest = hashlib.new(algorithm, Path(path).read_bytes()).digest()
    return f"{algorithm}-{base64.b64encode(digest).decode('ascii')}"


def precache_manifest(root: str | Path, files: Iterable[str], base_url: str = "/") -> dict:
    """Return {"entries": [{"url", "revision"}...], "merkle_root": ...} for the files of an offline bundle."""
    root = Path(root)
    names = sorted(set(files))
    entries = [{"url": base_url.rstrip("/") + "/" + n, "revision": sha256_file(root / n)} for n in names]
    return {"entries": entries, "merkle_root": merkle_root(e["revision"] for e in entries)}


def write_precache_manifest(root: str | Path, files: Iterable[str], out: str, base_url: str = "/") -> dict:
    data = precache_manifest(root, files, base_url)
    (Path(root) / out).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    return data


def release_digest(files: dict) -> str:
    """SHA-256 over the sorted lines "path sha256\\n": the value a release signature covers."""
    h = hashlib.sha256()
    for name, digest in sorted(files.items()):
        h.update(f"{name} {digest}\n".encode("utf-8"))
    return h.hexdigest()


def release_manifest(root: str | Path, files: Iterable[str], version: str) -> dict:
    """Return {"version": "<version>+<first 12 of digest>", "digest", "files": {path: sha256}}."""
    root = Path(root)
    fp = {n: sha256_file(root / n) for n in sorted(set(files))}
    digest = release_digest(fp)
    return {"version": f"{version}+{digest[:12]}", "digest": digest, "files": fp}


def check_release(root: str | Path, manifest: dict) -> list[str]:
    """What an installed app checks before switching to an update. An empty list means it is safe to switch."""
    root = Path(root)
    problems = []
    if release_digest(manifest.get("files", {})) != manifest.get("digest"):
        problems.append("LIST DAMAGED (digest does not match the file list)")
    for name, digest in sorted(manifest.get("files", {}).items()):
        p = root / name
        if not p.is_file():
            problems.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            problems.append(f"CHANGED  {name}")
    return problems
