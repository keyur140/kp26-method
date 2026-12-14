# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard init`: lay out a new KP26 project so nobody has to remember the structure.

No AI is involved. Everything comes from fixed templates, so the same answers always give the same files.
Existing files are never overwritten: they are listed as "kept" and left alone.

What it creates:
  PLAN.md                 the study plan to fill in and freeze (status DRAFT until `wizard lock`)
  study.yaml              settings the code reads: name, domain, seeds, freeze date, author
  src/main.py             a working analysis that already uses derived seeds, the freeze check and named facts
  tests/test_known_answer.py   fixed proof-first tests (known answer, null, same-seed-same-result)
  report/REPORT.template.md    a report whose numbers are {{placeholders}} filled by code
  DECISIONS.md, DEVIATIONS.md, ISSUES.md     the three public logs
  README.md, CITATION.cff, .zenodo.json, .gitignore
  data/raw/, data/dev/, results/, freeze/, knowledge/
  env/ENVIRONMENT.json    Python version, operating system and kp26kit version at set-up time
"""
from __future__ import annotations

import datetime as _dt
import json
import platform
import re
import sys
from pathlib import Path

from .. import __version__
from ..seeds import master_seed_from_date, sub_seed
from .config import ensure_gitignored
from .orcid import orcid_problem
from .study import dump_study

TEMPLATES = Path(__file__).resolve().parent / "templates"

DOMAINS = {
    "ai": ("AI and machine learning", "experiment", [
        "Models are named with an exact version, revision or file digest.",
        "Temperature 0 and a fixed seed for every AI call; every prompt and answer is saved with its SHA-256.",
        "Test items are sealed until the plan is frozen; development items use the development seed.",
        "If an AI judges answers, it is checked against human labels first.",
        "Prompts are blinded: no names, codes, years or months that would let a model remember the answer."]),
    "forecasting": ("Forecasting", "experiment", [
        "The forecast origin and horizon are fixed in the plan; the test period is sealed.",
        "A future-data guard runs first: change everything after the cut-off and confirm no earlier feature moves.",
        "Baselines to beat are named before the run (for example: last value, seasonal average).",
        "The scoring rule is fixed in the plan (for example MAE or Brier score) and written by code."]),
    "education": ("Education", "experiment", [
        "No learner names or contact details are stored; records use codes.",
        "Consent (and a parent's or guardian's consent for children) is recorded before any data is collected.",
        "The comparison group and the outcome measure are fixed before teaching starts.",
        "Results are reported for every group measured, including where nothing changed."]),
    "community": ("Community problem (Otla)", "community", [
        "The people affected were asked first, and their words are in the plan.",
        "Counts are done the same way each time: same route, same time of day, two counters, repeated walks.",
        "No faces, names, house numbers or exact home locations are recorded.",
        "Costs are worked out by code from prices someone actually checked, with the source and date written down.",
        "The plan says who could be harmed by this project and what will be done to avoid it."]),
    "software": ("Software and data pipelines", "experiment", [
        "The requirement and its acceptance tests are written before the change is made.",
        "Every release is fingerprinted and archived; a rebuild from source gives the same bytes where possible.",
        "Dependencies are pinned to exact versions."]),
    "other": ("Other", "experiment", []),
}


def slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "kp26-project"


def environment() -> dict:
    """What the project was set up on. No host name, user name or path: nothing personal."""
    return {"python": platform.python_version(), "implementation": platform.python_implementation(),
            "system": platform.system(), "release": platform.release(), "machine": platform.machine(),
            "kp26kit": __version__, "executable_name": Path(sys.executable).name}


def _plan(name, domain, question, hypothesis, freeze_date, dev_seed, author, checks, community) -> str:
    seed_line = (f"`{master_seed_from_date(freeze_date)}` (the freeze date {freeze_date})" if freeze_date
                 else "set on the day of the freeze (the freeze date written as YYYYMMDD)")
    extra = "\n".join(f"- [ ] {c}" for c in checks) or "- [ ] (add the checks that matter in your field)"
    community_part = """
## The people (fill this in before anything else)

- **The problem, in the words of the person who raised it:** ...
- **Who is affected:** ...
- **Who was asked, and what they said:** ...
- **Who could be harmed by this project, and how that is avoided:** ...
- **Who decides what happens with the results:** ...
""" if community else ""
    return f"""# Plan: {name}

**Status: DRAFT (not frozen).** Fill in every section, then freeze with `python -m kp26kit wizard lock`.
After the freeze this file may not change. A change after that is a deviation and goes in `DEVIATIONS.md`.

- **Domain:** {DOMAINS[domain][0]}
- **Author:** {author or "..."}
- **Master seed:** {seed_line}
- **Development seed:** `{dev_seed}` (used for all practice runs; never for the real result)
{community_part}
## 1. Question

{question or "What exactly do you want to find out? One sentence."}

## 2. What you expect (hypothesis)

{hypothesis or "What do you expect to see, and why? Write it so that the data could prove you wrong."}

## 3. What is measured

- **Outcome:** the one number that answers the question, and how it is computed.
- **Groups or conditions compared:** ...
- **Unit:** what one row of data is (a person, a day, a walk, a model answer).

## 4. Data

- **Source and licence:** ...
- **Period or sample:** ...
- **Sealed part:** which data stays unopened until this plan is frozen.
- **Left out, and why:** rules for removing data, decided now.

## 5. Test and pass/fail rule

- **Test:** in the template, a seeded permutation test on the difference in means.
- **Supported if:** p < 0.05 and the difference is in the expected direction.
- **Not supported if:** anything else. This is reported in the same place and size as a supported result.
- **More than one test?** Name the correction (Holm) here.

## 6. Proof first

- **Known-answer check:** plant an effect of known size in made-up data; the code must find it.
- **Null check:** plant nothing; the code must find nothing.
- Both run before every result (`tests/test_known_answer.py`, and at the top of `src/main.py`).

## 7. Checks for this kind of project

{extra}

## 8. What will be published

Code, plan, lock file, checksum file, results and the three logs (`DECISIONS.md`, `DEVIATIONS.md`, `ISSUES.md`),
whether the result is positive, null or negative.
"""


def _readme(name, domain) -> str:
    return f"""# {name}

A project that follows the [KP26 Method](https://github.com/keyur140/kp26-method): the plan is frozen before the
real data is opened, every random choice comes from one seed, every file is fingerprinted, code writes every
number, the pipeline is proved on a known answer first, and everything is reported.

Domain: {DOMAINS[domain][0]}. Set up with `kp26kit {__version__}`.

## Steps

```
python -m kp26kit wizard advise                 # what is missing, and what to do next (changes nothing)
python -m unittest discover -s tests            # the proof-first checks
python src/main.py                              # a development run (EXPLORATORY, development seed)
python -m kp26kit wizard lock                   # freeze the plan and code when PLAN.md is complete
python src/main.py --confirmatory               # the real run; refuses to start if anything frozen changed
python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md
python -m kp26kit wizard publish                # checks, then prepares GitHub / OSF / Zenodo / ORCID steps
```

The status of every claim here is in `PLAN.md` (what was promised), `results/` (what was found) and
`DEVIATIONS.md` (what changed in between).
"""


_REPORT = {
    "experiment": """# Report: {name}

*Every number below is filled in by code from `results/facts.json`. Do not type numbers into this file.*
*Render with:* `python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md`

The two groups had {{{{n_first}}}} and {{{{n_second}}}} values. The difference in means was {{{{difference:.3f}}}}
(permutation test, p = {{{{p_value:.4f}}}}).

Supported (one means yes, zero means no): {{{{supported}}}}.
""",
    "community": """# Report: {name}

*Every number below is filled in by code from `results/facts.json`. Do not type numbers into this file.*
*Render with:* `python -m kp26kit render report/REPORT.template.md results/facts.json results/REPORT.md`

Across {{{{areas}}}} areas and {{{{walks}}}} counting walks, the middle count was {{{{count_middle:g}}}}
(lowest {{{{count_low:g}}}}, highest {{{{count_high:g}}}}).

At the checked prices, the response would cost {{{{cost_per_day:,.2f}}}} a day, or {{{{cost_total:,.2f}}}} over
{{{{days}}}} days (between {{{{cost_total_low:,.2f}}}} and {{{{cost_total_high:,.2f}}}} using the lowest and highest counts).
""",
}

_LOGS = {
    "DECISIONS.md": "# Decisions\n\nEvery design choice and why it was made, newest last.\n\n| Date | Decision | Why |\n|---|---|---|\n",
    "DEVIATIONS.md": "# Deviations\n\nEvery change from the frozen plan. If this table is empty after the freeze, nothing changed.\n\n| Date | What changed | Why | Effect on the results |\n|---|---|---|---|\n",
    "ISSUES.md": "# Known issues\n\nProblems and limits that a reader should know about, including ones not yet fixed.\n\n| Date | Issue | Status |\n|---|---|---|\n",
}

_GITIGNORE = """__pycache__/
*.pyc
.pytest_cache/
# KP26 Wizard: local settings and secrets, never commit
wizard_config.json
.env
wizard_drafts/
publish/
"""


def init_project(root: str | Path, name: str, domain: str = "other", hypothesis: str = "", question: str = "",
                 freeze_date: str | None = None, author: str = "", orcid: str = "",
                 licence: str = "CC-BY-4.0") -> dict:
    """Create the project layout under `root`. Returns {"created": [...], "kept": [...], "root": str}."""
    if domain not in DOMAINS:
        raise ValueError(f"domain must be one of: {', '.join(DOMAINS)}")
    if not name.strip():
        raise ValueError("the project needs a name")
    if orcid:
        problem = orcid_problem(orcid)
        if problem:
            raise ValueError(f"ORCID iD {orcid!r}: {problem}")
    if freeze_date:
        _dt.date.fromisoformat(freeze_date)
    root = Path(root)
    kind = DOMAINS[domain][1]
    # The development seed is derived from the project name, so it is fixed, written down, and can never
    # equal a master seed (master seeds are 8-digit dates; this is below 10,000,000).
    dev_seed = sub_seed(0, "kp26-dev", slug(name), bits=23)
    study = {"name": name, "slug": slug(name), "domain": domain, "question": question, "hypothesis": hypothesis,
             "status": "draft", "freeze_date": freeze_date,
             "master_seed": master_seed_from_date(freeze_date) if freeze_date else None, "dev_seed": dev_seed,
             "author": author, "orcid": orcid, "licence": licence, "version": "0.1.0",
             "frozen_paths": ["PLAN.md", "study.yaml"], "watch": ["src/*", "tests/*"],
             "kp26kit": __version__}
    cff = (f'cff-version: 1.2.0\nmessage: "If you use this work, please cite it as below."\n'
           f"title: {json.dumps(name)}\ntype: software\nversion: 0.1.0\nlicense: {licence}\nauthors:\n"
           f"  - name: {json.dumps(author or 'FILL IN: your name')}\n"
           + (f'    orcid: "https://orcid.org/{orcid}"\n' if orcid else ""))
    zen = {"title": name, "upload_type": "software", "description": question or hypothesis or f"{name}: a KP26 Method project.",
           "creators": [dict({"name": author or "FILL IN: Family name, Given names"}, **({"orcid": orcid} if orcid else {}))],
           "license": licence, "access_right": "open", "keywords": ["KP26 Method", "reproducibility", DOMAINS[domain][0]]}
    files = {
        "PLAN.md": _plan(name, domain, question, hypothesis, freeze_date, dev_seed, author, DOMAINS[domain][2], kind == "community"),
        "study.yaml": dump_study(study, "Settings for this study. The code reads this file. Frozen together with PLAN.md.\n"
                                        "master_seed is the freeze date as YYYYMMDD; dev_seed is for practice runs only."),
        "README.md": _readme(name, domain),
        "src/main.py": (TEMPLATES / f"main_{kind}.py.txt").read_text(encoding="utf-8"),
        "tests/test_known_answer.py": (TEMPLATES / "test_known_answer.py.txt").read_text(encoding="utf-8"),
        "report/REPORT.template.md": _REPORT[kind].format(name=name),
        "CITATION.cff": cff,
        ".zenodo.json": json.dumps(zen, indent=2, ensure_ascii=False) + "\n",
        ".gitignore": _GITIGNORE,
        "env/ENVIRONMENT.json": json.dumps(environment(), indent=1, sort_keys=True) + "\n",
        "data/raw/README.md": "# Raw data\n\nPut the real data here, unchanged. Write its source, licence and download date in PLAN.md.\nNever put personal data here unless the plan says how it is protected.\n",
        "data/dev/README.md": "# Development data\n\nPractice and made-up data only. It uses the development seed and is never mixed with the real result.\n",
        "results/README.md": "# Results\n\nWritten by code (`src/main.py`). Do not edit by hand.\n",
        "freeze/README.md": "# Freeze\n\n`FREEZE.json` is written here by `python -m kp26kit wizard lock` (the kp26kit core). Nothing else writes to this folder.\nRecord its merkle_root somewhere you cannot change later (an OSF registration or a Zenodo record).\n",
        "knowledge/README.md": "# Project knowledge\n\nPut .md or .txt notes here (field guides, definitions, local rules). `python -m kp26kit wizard ask \"...\"` searches them\ntogether with the KP26 knowledge base. Do not put private or personal data here.\n",
        **_LOGS,
    }
    created, kept = [], []
    for rel, text in files.items():
        p = root / rel
        if p.exists():
            kept.append(rel)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        created.append(rel)
    ensure_gitignored(root)
    return {"root": str(root), "created": created, "kept": kept, "dev_seed": dev_seed, "study": study}
