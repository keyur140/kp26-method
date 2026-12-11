# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Fingerprints for edge-first, offline web apps (PWAs).

sri()               Subresource Integrity value for a file, e.g. "sha384-...", for <script integrity="...">.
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
