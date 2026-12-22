# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Keep private data and secrets out of AI prompts (Wizard trap 3: the data leak).

redact()        replaces e-mail addresses, phone numbers, long ID numbers, card-like numbers, IP addresses and
                API keys or tokens with labelled placeholders, and counts what it removed.
find_secrets()  finds API keys and tokens in text (used by advise to stop a key being published).
secret_kinds()  the same for a file of any size (used on every file that goes into a package).

Honest limit: this is a pattern screen, not encryption and not a guarantee. A model has to read what it is sent,
so nothing sent to a cloud model can be encrypted from that model. Names, addresses and free-text personal
stories are not reliably caught. Do not paste raw, sensitive data into a prompt; use a local model (Ollama)
for anything that must not leave the machine.
"""
from __future__ import annotations

import re
from typing import BinaryIO

CLOUD_WARNING = (
    "You are about to send text to a third-party cloud AI service (Anthropic). "
    "Do not include raw, sensitive or personal data. E-mails, phone numbers, ID numbers and keys are removed "
    "automatically, but names and free text are not. For private data, use a local model (provider \"ollama\")."
)

SECRET_PATTERNS = [
    ("ANTHROPIC_KEY", re.compile(r"sk-ant-[A-Za-z0-9_\-]{16,}")),
    ("OPENAI_STYLE_KEY", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("GITHUB_TOKEN", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}")),
    ("AWS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("BEARER_TOKEN", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{24,}")),
]

PII_PATTERNS = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("CARD", re.compile(r"\b(?:\d{4}[ -]){3}\d{4}\b")),
    ("ID_NUMBER", re.compile(r"(?<![\w.])\d{9,}(?!\w)(?!\.\d)")),
    ("PHONE", re.compile(r"(?<![\w.])\+?\d[\d ()\-]{7,18}\d(?!\w)")),          # kept only if it has 9 or more digits
]


def find_secrets(text: str) -> list[tuple[str, str]]:
    """Return (kind, first 8 characters + '...') for every key or token found."""
    out = []
    for kind, pat in SECRET_PATTERNS:
        for m in pat.finditer(text):
            out.append((kind, m.group(0)[:8] + "..."))
    return out


def secret_kinds(stream: BinaryIO, chunk: int = 1 << 20, overlap: int = 8192) -> list[str]:
    """The kinds of key or token in a file of any size, read in pieces. Consecutive pieces overlap, so a key that
    lies across the edge of a piece is still seen whole."""
    kinds: set[str] = set()
    tail = b""
    while block := stream.read(chunk):
        window = tail + block
        kinds |= {kind for kind, _ in find_secrets(window.decode("utf-8", "ignore"))}
        tail = window[-overlap:]
    return sorted(kinds)


def redact(text: str) -> tuple[str, dict[str, int]]:
    """Return (text with secrets and personal identifiers replaced, {kind: count})."""
    counts: dict[str, int] = {}

    def sub(kind, pat, s):
        def repl(m):
            if kind == "PHONE" and sum(c.isdigit() for c in m.group(0)) < 9:
                return m.group(0)                       # a date or a short number, not a phone number
            counts[kind] = counts.get(kind, 0) + 1
            return f"[{kind} REMOVED]"
        return pat.sub(repl, s)

    for kind, pat in SECRET_PATTERNS + PII_PATTERNS:
        text = sub(kind, pat, text)
    return text, counts
