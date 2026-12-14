# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard runs`: read the Wizard's AI log and say what changed between calls, and whether the log is intact.

Every AI call the Wizard makes is written to logs/WIZARD_LOG.jsonl by the Wizard itself (never by the model):
which provider and model, the SHA-256 of the instructions and of the whole prompt, the settings, the kp26kit
version, and the SHA-256 of the answer. From 1.2.2 each line also carries `prev`, the SHA-256 of the line
before it, so a removed or edited line breaks the chain.

runs(root) reads only. It reports
  CHANGES    the model, the provider, the instructions, the settings or the kp26kit version differ from the
             previous call. This is "silent drift" made visible; a change is not an error, but it must be known.
  PROBLEMS   a line that is not valid, a broken chain, or a saved prompt or answer that no longer has the
             fingerprint the log recorded.
The log vouches for itself only as far as it is fingerprinted elsewhere: keep it in git and in SHA256SUMS.txt.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..hashing import sha256_bytes

LOG = "logs/WIZARD_LOG.jsonl"
SEPARATOR = "\n\n=====\n\n"
WATCHED = (("provider", "provider"), ("model", "model"), ("system_sha256", "instructions (system prompt and rules)"),
           ("settings", "settings"), ("kit", "kp26kit version"))


def last_line_sha256(path: Path) -> str | None:
    """SHA-256 of the last non-empty line of the log, or None for a new log."""
    if not path.is_file():
        return None
    lines = [ln for ln in path.read_text(encoding="utf-8").split("\n") if ln.strip()]
    return sha256_bytes(lines[-1].encode("utf-8")) if lines else None


def runs(root: str | Path = ".") -> dict:
    """Return {"entries": [...], "changes": [...], "problems": [...], "models": [...]} for a project's AI log."""
    root = Path(root)
    path = root / LOG
    out = {"entries": [], "changes": [], "problems": [], "models": []}
    if not path.is_file():
        return out
    prev_line, prev_ai, chained = None, None, False
    for n, line in enumerate((ln for ln in path.read_text(encoding="utf-8").split("\n") if ln.strip()), 1):
        try:
            e = json.loads(line)
            if not isinstance(e, dict):
                raise ValueError("not an object")
        except ValueError as err:
            out["problems"].append(f"entry {n}: not valid JSON ({err})")
            prev_line = line
            continue
        out["entries"].append(e)
        if "prev" in e:
            want = sha256_bytes(prev_line.encode("utf-8")) if prev_line is not None else None
            if e["prev"] != want:
                out["problems"].append(f"entry {n}: CHAIN BROKEN (a line before it was removed, added or edited)")
            chained = True
        elif chained:
            out["problems"].append(f"entry {n}: CHAIN BROKEN (this line has no link to the one before it)")
        prev_line = line
        digest = e.get("prompt_sha256")
        if not digest:
            continue
        label = f"{e.get('provider', '?')}/{e.get('model', '?')}"
        if label not in out["models"]:
            out["models"].append(label)
        if prev_ai is not None:
            for key, name in WATCHED:
                if key in e and key in prev_ai and e[key] != prev_ai[key]:
                    out["changes"].append(f"entry {n} ({e.get('kind', '?')}, {e.get('when', '?')}): {name} changed"
                                          + (f" from {prev_ai[key]} to {e[key]}" if key in ("provider", "model", "kit") else ""))
        prev_ai = e
        saved = root / "logs" / "wizard" / f"{str(digest)[:16]}.prompt.txt"
        if saved.is_file():
            system, sep, prompt = saved.read_text(encoding="utf-8").partition(SEPARATOR)
            if not sep or sha256_bytes((system + "\n\n" + prompt).encode("utf-8")) != digest:
                out["problems"].append(f"entry {n}: the saved prompt was changed after the call ({saved.name})")
        else:
            out["problems"].append(f"entry {n}: the saved prompt is missing ({saved.name})")
        answer = root / "logs" / "wizard" / f"{str(digest)[:16]}.answer.txt"
        if e.get("response_sha256"):
            if not answer.is_file():
                out["problems"].append(f"entry {n}: the saved answer is missing ({answer.name})")
            elif sha256_bytes(answer.read_text(encoding="utf-8").encode("utf-8")) != e["response_sha256"]:
                out["problems"].append(f"entry {n}: the saved answer was changed after the call ({answer.name})")
    return out


def format_runs(r: dict) -> str:
    if not r["entries"] and not r["problems"]:
        return "No AI calls are logged in this project (no logs/WIZARD_LOG.jsonl). Nothing was changed."
    kinds: dict[str, int] = {}
    for e in r["entries"]:
        kinds[e.get("kind", "?")] = kinds.get(e.get("kind", "?"), 0) + 1
    lines = [f"{len(r['entries'])} logged call(s): " + ", ".join(f"{v} {k}" for k, v in sorted(kinds.items())),
             "Models used: " + (", ".join(r["models"]) or "none")]
    lines.append(f"\nCHANGES BETWEEN CALLS: {len(r['changes'])}")
    lines += [f"  {c}" for c in r["changes"]]
    lines.append(f"\nPROBLEMS WITH THE LOG: {len(r['problems'])}")
    lines += [f"  {p}" for p in r["problems"]]
    lines.append("\nNothing was changed. The log is only as safe as its fingerprint: keep it in git and in SHA256SUMS.txt.")
    return "\n".join(lines)
