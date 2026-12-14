# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""A small local knowledge base with keyword search (no embeddings, no network, no dependencies).

Markdown and text files are cut into passages (a heading plus the text under it, about 1,200 characters,
ended at a sentence). A question is matched to passages with BM25, a standard keyword-ranking formula, written here
with the standard library. The top passages are shown to the user, or put into an AI prompt so the model
answers from the lab's own texts instead of from memory.

Where passages come from, in order:
  1. the cards shipped with kp26kit   (kp26kit/wizard/knowledge/*.md: the method, seeds, publishing, ethics, Otla)
  2. the author's three books          (kp26kit/wizard/knowledge/books/*.md)
  3. the project's own folder          (<project>/knowledge/*.md or *.txt)
  4. the user's private folder         (~/.kp26kit/knowledge/), never part of any repository

Search is deterministic: the same files and the same question always give the same passages in the same order.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

PACKAGE_DIR = Path(__file__).resolve().parent / "knowledge"
MAX_CHARS = 1200
K1, B = 1.5, 0.75

STOP = frozenset("""a an and are as at be but by can do does for from has have how i if in into is it its me my of on
or our so that the their then there these this to was we were what when where which who why will with you your
not no than them they he she his her been being also about any all each more most such only own same too very
just should would could may might must shall did done having had am""".split())

_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
_HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_BOOK_HEADING = re.compile(r"^(?:Chapter|Part|Appendix) [A-Za-z0-9\-]+[:.] \S.*$")
_SPACED_CHAPTER = re.compile(r"^C H A P T E R(?: [A-Z])+\s*$")


@dataclass(frozen=True)
class Passage:
    source: str      # file name, e.g. "method.md" or "books/universal-ethical-charter-for-ai.md"
    heading: str
    text: str
    score: float = 0.0

    def cite(self) -> str:
        return f"{self.source} > {self.heading}" if self.heading else self.source


def tokens(text: str) -> list[str]:
    """Lower-case words without stop words, with a light plural/verb-ending strip ("seeds" -> "seed")."""
    out = []
    for w in _WORD.findall(text.lower()):
        if w in STOP or len(w) < 2:
            continue
        for suf in ("ing", "ies", "es", "s", "ed"):
            if len(w) > len(suf) + 3 and w.endswith(suf):
                w = w[: -len(suf)] + ("y" if suf == "ies" else "")
                break
        out.append(w)
    return out


def _plain_heading(line: str) -> str:
    """Headings in plain text taken from a book: "Chapter 9: Do Not Harm the Innocent", "Part IV: ...", "Appendix B: ..."."""
    if len(line) <= 90 and "..." not in line and _BOOK_HEADING.match(line) and not line.rstrip().endswith((".", ",", ";")):
        return line.strip()
    return ""


def split_passages(text: str, source: str) -> list[Passage]:
    """Cut a Markdown or plain-text document into passages, keeping the nearest heading with each one.

    Works on Markdown (blank lines between paragraphs, # headings) and on hard-wrapped text from a book
    (one line per printed line, chapter lines as headings). A passage ends at a heading, or at the first
    blank line or sentence end after it has reached about MAX_CHARS characters."""
    lines = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        while len(raw) > MAX_CHARS:                    # a whole paragraph on one line: cut at a sentence end
            cut = max(raw.rfind(". ", 0, MAX_CHARS), raw.rfind("? ", 0, MAX_CHARS), raw.rfind("! ", 0, MAX_CHARS)) + 1
            cut = cut or raw.rfind(" ", 0, MAX_CHARS) + 1 or MAX_CHARS
            lines.append(raw[:cut].rstrip())
            raw = raw[cut:].lstrip()
        lines.append(raw)
    heading, buf, size, out = "", [], 0, []

    def flush():
        nonlocal buf, size
        body = "\n".join(buf).strip()
        if body:
            out.append(Passage(source, heading, body))
        buf, size = [], 0

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        i += 1
        m = _HEADING.match(line)
        new_heading = m.group(2) if m else _plain_heading(line)
        if not new_heading and _SPACED_CHAPTER.match(line):
            while i < len(lines) and not lines[i].strip():
                i += 1
            new_heading = "Chapter: " + lines[i].strip() if i < len(lines) else ""
            i += 1
        if new_heading:
            flush()
            heading = new_heading
            continue
        if not line.strip():
            if size >= MAX_CHARS:
                flush()
            elif buf and buf[-1] != "":
                buf.append("")
            continue
        buf.append(line)
        size += len(line) + 1
        if size >= MAX_CHARS and line.endswith((".", "?", "!", "\u201d", '"', ")")) or size >= MAX_CHARS * 2:
            flush()
    flush()
    return out


def knowledge_dirs(root: str | Path | None = None, private: bool = True) -> list[Path]:
    dirs = [PACKAGE_DIR, PACKAGE_DIR / "books"]
    if root is not None:
        dirs.append(Path(root) / "knowledge")
    if private:
        dirs.append(Path.home() / ".kp26kit" / "knowledge")
    return dirs


def load_passages(dirs: Iterable[str | Path]) -> list[Passage]:
    """Every passage from every .md and .txt file directly inside the given folders (sorted, so order is fixed)."""
    out = []
    for d in dirs:
        d = Path(d)
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            if p.is_file() and p.suffix.lower() in (".md", ".txt") and p.name.lower() != "readme.md":
                name = p.name if d.name != "books" else f"books/{p.name}"
                out.extend(split_passages(p.read_text(encoding="utf-8", errors="replace"), name))
    return out


def search(query: str, passages: Iterable[Passage] | None = None, k: int = 3,
           root: str | Path | None = None) -> list[Passage]:
    """Return the k passages that best match the query (BM25). An empty list means nothing matched."""
    docs = list(passages) if passages is not None else load_passages(knowledge_dirs(root))
    q = set(tokens(query))
    if not docs or not q:
        return []
    toks = [tokens(d.heading + " " + d.heading + " " + d.text) for d in docs]   # heading words count twice
    avg = sum(len(t) for t in toks) / len(toks) or 1.0
    df: dict[str, int] = {}
    for t in toks:
        for w in set(t) & q:
            df[w] = df.get(w, 0) + 1
    scored = []
    for i, (d, t) in enumerate(zip(docs, toks)):
        if not t:
            continue
        score = 0.0
        for w in q:
            f = t.count(w)
            if f:
                idf = math.log(1 + (len(docs) - df[w] + 0.5) / (df[w] + 0.5))
                score += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * len(t) / avg))
        if score > 0:
            scored.append((-score, i, d))
    scored.sort()
    return [Passage(d.source, d.heading, d.text, round(-s, 4)) for s, _, d in scored[:k]]


def format_passages(found: Iterable[Passage]) -> str:
    """Passages as quoted text with their sources, for the screen or for a prompt."""
    blocks = [f"[{n}] {p.cite()}\n{p.text}" for n, p in enumerate(found, 1)]
    return "\n\n".join(blocks) if blocks else "(no matching passage in the knowledge base)"
