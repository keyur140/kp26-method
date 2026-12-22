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

Every file name goes through kp26kit.paths: a manifest is data from outside, so a name with "..", an absolute
path or a link that leads out of the app folder is refused, never followed. check_release() also refuses a
manifest that is not an object, lists no files, or holds a digest that is not 64 hexadecimal characters:
"nothing to check" is not "safe to switch".
"""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Iterable

from .hashing import CHUNK, merkle_root_paths, sha256_file
from .paths import UnsafePath, is_sha256, safe_name, safe_path


def sri(path: str | Path, algorithm: str = "sha384") -> str:
    if algorithm not in ("sha256", "sha384", "sha512"):
        raise ValueError("SRI allows sha256, sha384 or sha512")
    h = hashlib.new(algorithm)
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return f"{algorithm}-{base64.b64encode(h.digest()).decode('ascii')}"


# Characters a browser leaves as they are inside a URL path. (Written here: core modules import no network library.)
_URL_SAFE = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~/!$&'()*+,;=:@")


def _url_path(name: str) -> str:
    return "".join(chr(b) if b in _URL_SAFE else f"%{b:02X}" for b in name.encode("utf-8"))


def precache_manifest(root: str | Path, files: Iterable[str], base_url: str = "/") -> dict:
    """Return {"entries": [{"url", "revision"}...], "merkle_rule": "kp26-v2", "merkle_root": ...} for an offline bundle.

    The root is the path-bound rule kp26-v2 over {file name: SHA-256}, the same rule a freeze uses, so two files
    that swap their contents give a different root. (Up to 1.2.2 it was the digest-only rule kp26-v1.)
    In "url" a space, "#", "?" or "%" of a file name is percent-encoded; the root covers the name as it is on disk."""
    names = sorted(set(files))
    digests = {n: sha256_file(safe_path(root, n)) for n in names}
    entries = [{"url": base_url.rstrip("/") + "/" + _url_path(n), "revision": digests[n]} for n in names]
    return {"entries": entries, "merkle_rule": "kp26-v2", "merkle_root": merkle_root_paths(digests)}


def write_precache_manifest(root: str | Path, files: Iterable[str], out: str, base_url: str = "/") -> dict:
    data = precache_manifest(root, files, base_url)
    safe_path(root, out).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    return data


def release_digest(files: dict) -> str:
    """SHA-256 over the sorted lines "path sha256\\n": the value a release signature covers."""
    h = hashlib.sha256()
    for name, digest in sorted(files.items()):
        h.update(f"{name} {digest}\n".encode("utf-8"))
    return h.hexdigest()


def release_manifest(root: str | Path, files: Iterable[str], version: str) -> dict:
    """Return {"version": "<version>+<first 12 of digest>", "digest", "files": {path: sha256}}."""
    names = sorted(set(files))
    if not names:
        raise ValueError("a release needs at least one file")
    fp = {n: sha256_file(safe_path(root, n)) for n in names}
    digest = release_digest(fp)
    return {"version": f"{version}+{digest[:12]}", "digest": digest, "files": fp}


def manifest_problems(manifest: object) -> list[str]:
    """Problems with the shape of a release manifest, before any file is opened. Empty means well formed."""
    if not isinstance(manifest, dict):
        return ["BAD MANIFEST (not a JSON object)"]
    problems = []
    files = manifest.get("files")
    if not isinstance(files, dict) or not files:
        return ["BAD MANIFEST (it lists no files; an empty update is never safe to switch to)"]
    if not isinstance(manifest.get("version"), str) or not manifest["version"].strip():
        problems.append("BAD MANIFEST (no version)")
    if not is_sha256(manifest.get("digest")):
        problems.append("BAD MANIFEST (digest is not 64 lower-case hexadecimal characters)")
    for name, digest in files.items():
        try:
            safe_name(name)
        except UnsafePath as e:
            problems.append(f"UNSAFE PATH {e}")
            continue
        if not is_sha256(digest):
            problems.append(f"BAD DIGEST {name}")
    return problems


def check_release(root: str | Path, manifest: dict) -> list[str]:
    """What an installed app checks before switching to an update. An empty list means it is safe to switch.

    The manifest is treated as hostile: it must be well formed, list at least one file, and name only files
    inside `root`. Any problem keeps the old version. (A signature over "version\\ndigest" is the caller's check.)"""
    problems = manifest_problems(manifest)
    if problems:
        return problems
    files = manifest["files"]
    if release_digest(files) != manifest["digest"]:
        problems.append("LIST DAMAGED (digest does not match the file list)")
    for name, digest in sorted(files.items()):
        try:
            p = safe_path(root, name)
        except UnsafePath as e:
            problems.append(f"UNSAFE PATH {e}")
            continue
        if not p.is_file():
            problems.append(f"MISSING  {name}")
        elif sha256_file(p) != digest:
            problems.append(f"CHANGED  {name}")
    return problems
