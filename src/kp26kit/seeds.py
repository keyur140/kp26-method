# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Seeds, following SEED_STANDARD.md.

Rule 1  The master seed is the date the design was frozen, written as YYYYMMDD (e.g. 2026-10-25 -> 20261025).
Rule 2  Every other seed is derived from it: SHA-256 of "<master>:<stream>:<stream>..." -> first 8 bytes,
        big-endian, modulo 2**bits (default 32 bits, so it is valid for NumPy, PyTorch and Python's random).
Rule 3  Development data uses a separate seed, and its items must never equal registered items.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
from typing import Callable, Hashable, Iterable


class SeedCollision(AssertionError):
    """Raised when development items and registered items overlap (two-seed rule broken)."""


def master_seed_from_date(date: str | _dt.date) -> int:
    """Return the master seed for a freeze date: '2026-10-25' -> 20261025."""
    if isinstance(date, str):
        date = _dt.date.fromisoformat(date)
    return date.year * 10000 + date.month * 100 + date.day


def sub_seed(master: int, *stream: object, bits: int = 32) -> int:
    """Derive an independent, named sub-seed from the master seed.

    The same (master, stream) always gives the same number; different stream names give unrelated numbers.
    """
    if not isinstance(master, int) or isinstance(master, bool):
        raise TypeError("master seed must be an int")
    if not 1 <= bits <= 64:
        raise ValueError("bits must be between 1 and 64")
    message = ":".join([str(master), *(str(s) for s in stream)]).encode("utf-8")
    value = int.from_bytes(hashlib.sha256(message).digest()[:8], "big")
    return value % (2 ** bits)


def assert_disjoint(dev: Iterable[Hashable], registered: Iterable[Hashable],
                    key: Callable[[object], Hashable] | None = None) -> None:
    """Fail loudly if any development item equals a registered item (the two-seed rule self-check)."""
    k = key or (lambda x: x)
    reg = {k(x) for x in registered}
    overlap = sorted({repr(k(x)) for x in dev if k(x) in reg})
    if overlap:
        shown = ", ".join(overlap[:5]) + (" ..." if len(overlap) > 5 else "")
        raise SeedCollision(f"{len(overlap)} development item(s) also appear in the registered set: {shown}")
