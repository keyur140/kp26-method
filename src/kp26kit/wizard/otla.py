# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The Otla module: from a problem someone noticed in their own street to a small, checkable project.

An otla is the raised platform in front of a Gujarati house where neighbours sit, talk and work things out.
start_otla() takes a problem in the person's own words and lays out a community project (see docs/OTLA.md):
who is affected and who must be asked, what to count and how to count it the same way each time, what a
response would cost (worked out by code from prices someone checked), who could be harmed, and a first pilot.

With no AI this is entirely template-driven. With an AI model, the model may add a page of labelled IDEAS to
the project (report/OTLA_IDEAS.md, saved through the same write guard as all AI output); it is told not to state any number, and the page says plainly
that it is unverified brainstorming. Counts, costs and results only ever come from src/main.py.
"""
from __future__ import annotations

from pathlib import Path

from . import knowledge
from .build import confirm_cloud, log_round, prompt, system_prompt
from .guard import safe_write
from .llm import complete
from .scaffold import init_project, slug

IDEAS_FILE = "report/OTLA_IDEAS.md"

COUNTING_GUIDE = """# How to count (so that two people get the same answer)

1. **Split the place into areas** you can walk in under an hour. Give each a short name. Draw them on paper.
2. **Fix the route and the time.** Same route, same time of day, every walk. Early morning is usually best.
3. **Two counters walk together** and count separately, then compare at the end. Write both numbers down.
4. **Repeat.** At least three walks per area, on different days. One walk is a guess; three show the spread.
5. **Write each walk as one row** in `data/raw/counts.csv`: `date,area,counter,count`. Use initials or a code for the counter.
6. **Never record** faces, names, house numbers or exact home locations. Count, do not identify.
7. **Report the range, not one number.** The code reports the middle count with the lowest and highest.

Costs go in `data/raw/costs.json`. Check a real price at a real shop, and write the shop type and date in
`DECISIONS.md`. The code multiplies; people only supply what they actually checked.
"""


def start_otla(root: str | Path, problem: str, place: str = "", name: str = "", author: str = "", orcid: str = "",
               cfg: dict | None = None, transport=None, confirm=None, say=print) -> dict:
    """Create a community project for `problem`. Returns init_project()'s result plus "ideas" and "banner"."""
    if not problem.strip():
        raise ValueError("describe the problem in a sentence or two")
    root = Path(root)
    name = name or ("Otla: " + " ".join(problem.split()[:8]).rstrip(".,;:"))
    question = f"{problem.strip()}" + (f" (Place: {place.strip()})" if place.strip() else "")
    result = init_project(root, name, "community", question=question, author=author, orcid=orcid)
    guide = root / "COUNTING.md"
    if not guide.exists():
        guide.write_text(COUNTING_GUIDE, encoding="utf-8", newline="\n")
        result["created"].append("COUNTING.md")
    result.update(ideas="", banner="", slug=slug(name))
    cfg = cfg or {"provider": "none"}
    if cfg.get("provider", "none") == "none":
        return result
    if not confirm_cloud(cfg, confirm, say):
        result["banner"] = "[WIZARD: cloud call declined. The project was set up from templates only.]"
        return result
    found = knowledge.search(problem + " community consent harm count", k=3, root=root)
    res = complete(cfg, system_prompt(), prompt("otla", problem=problem, place=place or "(not given)",
                                                knowledge=knowledge.format_passages(found)), transport)
    log_round(root, {"kind": "otla", "ok": res.ok}, res)
    if not res.ok:
        result["banner"] = res.banner()
        return result
    if not (root / IDEAS_FILE).exists():
        safe_write(root, IDEAS_FILE,
                   "# Otla ideas (UNVERIFIED brainstorming by an AI model)\n\n"
                   "*Nothing on this page has been checked. It contains ideas, not findings. Any number that matters must be\n"
                   "counted or computed by the project's code. Talk these through with the people affected before acting.*\n\n"
                   + res.text.strip() + "\n")
        result["created"].append(IDEAS_FILE)
    result["ideas"] = res.text
    return result
