# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard wisdom`: one saying from the author's books, quoted word for word with its source.

No AI and no network. The sayings are cut out of the book files in knowledge/books/ by fixed rules:
  - *Wisdom for Living True*: the English meaning printed under each verse, with the attribution line the book
    gives, and the short "tattva" that closes or opens a chapter;
  - *Sanatana Dharma: The Eternal Path*: each quoted verse that the book prints with its source.
Nothing is paraphrased or generated: a test checks that every saying is found in its book.

Which saying is shown is not random in the hidden sense. By default it is the saying of the day: the date as a
number (YYYYMMDD) is the seed, so everyone sees the same one on the same day. `--seed N` picks another.
"""
from __future__ import annotations

import datetime as _dt
import re
from dataclasses import dataclass
from pathlib import Path

from ..seeds import sub_seed
from .knowledge import PACKAGE_DIR

BOOKS = PACKAGE_DIR / "books"
AUTHOR = "Keyur Shaileshkumar Patel"
_SPACED = re.compile(r"^(?:[A-Z]{1,6} ){2,}[A-Z]{1,6}\s*$")          # "T H E M E A N I N G"
_PAGE = re.compile(r"^\d{1,4}$")
_QUOTED = re.compile(r"“([^“”]{30,400})”\s+— ([^\n]{3,90}(?:\n[a-z][^\n]{0,30}(?=\n))?)")
_END = (".", "?", "!", "”")


@dataclass(frozen=True)
class Saying:
    text: str
    attribution: str     # as the book prints it; may be empty
    book: str

    def __str__(self) -> str:
        lines = [f"“{self.text}”"]
        if self.attribution:
            lines.append(f"  {self.attribution}")
        lines.append(f"  From: {self.book}, by {AUTHOR}")
        return "\n".join(lines)


def _clean(text: str) -> str:
    return " ".join(text.replace("\x02", "-").split())


def _stop(line: str) -> bool:
    return not line.strip() or bool(_SPACED.match(line) or _PAGE.match(line.strip()))


def _living_true(text: str) -> list[Saying]:
    book, out, lines = "Wisdom for Living True", [], text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("T H E M E A N I N G"):
            j, body = i + 1, []
            while j < len(lines) and not _stop(lines[j]):
                body.append(lines[j])
                j += 1
                if body[-1].rstrip().endswith(_END):
                    break
            if not body or not body[-1].rstrip().endswith(_END):
                continue
            who = []
            if j < len(lines) and not _stop(lines[j]):
                who.append(lines[j])
                nxt = lines[j + 1] if j + 1 < len(lines) else ""
                if nxt and not _stop(nxt) and len(nxt) < 40 and nxt[:1].islower():
                    who.append(nxt)
            out.append(Saying(_clean(" ".join(body)), _clean(" ".join(who)), book))
        elif line.startswith("T H E TAT T VA O F"):
            j, body = i + 1, []
            while j < len(lines) and not _stop(lines[j]) and len(body) < 6:
                body.append(lines[j])
                j += 1
            if body and body[-1].rstrip().endswith(_END):
                out.append(Saying(_clean(" ".join(body)), "The tattva (essence) of a chapter, in the author's words", book))
    return out


def _eternal_path(text: str) -> list[Saying]:
    return [Saying(_clean(q), _clean(src), "Sanatana Dharma: The Eternal Path") for q, src in _QUOTED.findall(text)]


def sayings(books: str | Path = BOOKS) -> list[Saying]:
    """Every saying, in a fixed order (book, then place in the book), without repeats."""
    books, out, seen = Path(books), [], set()
    for name, cut in (("wisdom-for-living-true.md", _living_true), ("sanatana-dharma.md", _eternal_path)):
        p = books / name
        if p.is_file():
            for s in cut(p.read_text(encoding="utf-8")):
                if s.text not in seen:
                    seen.add(s.text)
                    out.append(s)
    return out


def today_seed(today: _dt.date | None = None) -> int:
    d = today or _dt.date.today()
    return d.year * 10000 + d.month * 100 + d.day


def pick(seed: int, about: str = "", pool: list[Saying] | None = None) -> Saying | None:
    """The saying for a seed. `about` keeps only sayings that contain that word (in the text or its source)."""
    pool = sayings() if pool is None else pool
    if about:
        word = about.lower()
        pool = [s for s in pool if word in s.text.lower() or word in s.attribution.lower()]
    if not pool:
        return None
    return pool[sub_seed(seed, "wisdom") % len(pool)]
