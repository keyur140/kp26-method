# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Command line for the Wizard: python -m kp26kit wizard <command> ...

  init      [DIR] --name N --domain D [--hypothesis H] [--question Q] [--freeze-date YYYY-MM-DD] [--author A] [--orcid ID]
            set up a project (asks for anything missing when run in a terminal). Domains: ai, forecasting,
            education, community, software, other
  otla      "PROBLEM" [DIR] [--place P]    turn a community problem into a count-and-cost project (see docs/OTLA.md)
  ask       "QUESTION"                     search the knowledge base; an AI model, if configured, answers from the passages
  advise    [--ai] [--strict]              read-only health check and next steps; changes nothing
  build     "IDEA" [--run]                 AI drafts src/main.py, tests run, failures go back for up to 3 fixes
  audit     FILE                           fixed safety rules, plus an AI review if a model is configured
  lock      [--date YYYY-MM-DD]            freeze plan and code (kp26kit core; no AI)
  publish   [--service S] [--upload S] [--sandbox]   check, prepare publish/, show the steps; upload only when asked
  config    [--provider none|claude|ollama]          write a starter wizard_config.json (git-ignored, no key inside)
  runs                                     read the AI log: what changed between calls, and is the log intact
  check                                    the health check as a yes or no (exit code 1 if anything must be fixed)
  hook      [--install | --remove]         a git pre-commit hook that runs `check`; never replaces another hook
  wisdom    [--seed N] [--about WORD]      one saying from the author's books, quoted with its source

`advise --board` shows the same findings seated as an advisory board, with the questions each seat asks.

Every command takes --root DIR (default: the current folder). `python -m kp26kit wizard "some idea"` is short for build.
With no AI configured, or when the AI cannot be reached, each command says so and works in manual mode.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import knowledge
from . import hook as hook_mod
from . import wisdom as wisdom_mod
from .advise import advise, format_board, format_findings
from .build import ask, audit, build, confirm_cloud, prompt, system_prompt
from .config import ConfigError, load_config, write_config_template
from .llm import complete
from .lock import LockRefused, lock
from .otla import start_otla
from .runlog import format_runs, runs
from .publish import (SERVICES, PublishRefused, check_orcid, guide, preflight, prepare, upload_github, upload_osf,
                      upload_zenodo)
from .scaffold import DOMAINS, init_project

COMMANDS = ("init", "otla", "ask", "advise", "build", "audit", "lock", "publish", "config", "wisdom", "runs", "check", "hook")


def _interactive() -> bool:
    return sys.stdin is not None and sys.stdin.isatty()


def _yes(question: str) -> bool:
    """Ask a yes/no question. With no terminal to ask in, the answer is no."""
    if not _interactive():
        print(f"{question} [no terminal to ask in: taken as NO]")
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def _typed(question: str) -> str:
    if not _interactive():
        print("[no terminal to ask in: nothing will be uploaded]")
        return ""
    return input(question)


def _need(value: str | None, question: str, default: str = "") -> str:
    if value:
        return value
    if _interactive():
        return input(f"{question}{f' [{default}]' if default else ''}: ").strip() or default
    return default


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="kp26kit wizard", description="The KP26 Wizard: set up, check, draft and publish a KP26 project.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, **kw):
        s = sub.add_parser(name, **kw)
        s.add_argument("--root", default=".")
        return s

    s = add("init"); s.add_argument("dir", nargs="?"); s.add_argument("--name"); s.add_argument("--domain", choices=sorted(DOMAINS))
    s.add_argument("--hypothesis", default=""); s.add_argument("--question", default=""); s.add_argument("--freeze-date")
    s.add_argument("--author", default=""); s.add_argument("--orcid", default=""); s.add_argument("--licence", default="CC-BY-4.0")
    s = add("otla"); s.add_argument("problem", nargs="?"); s.add_argument("dir", nargs="?"); s.add_argument("--place", default="")
    s.add_argument("--name", default=""); s.add_argument("--author", default=""); s.add_argument("--orcid", default="")
    s = add("ask"); s.add_argument("question"); s.add_argument("-k", type=int, default=3)
    s = add("advise"); s.add_argument("--ai", action="store_true"); s.add_argument("--strict", action="store_true")
    s.add_argument("--board", action="store_true", help="group the findings by advisory seat, with each seat's questions")
    s = add("build"); s.add_argument("idea"); s.add_argument("--run", action="store_true",
                                                             help="run the AI-written code and tests without asking again")
    s = add("audit"); s.add_argument("file")
    s = add("lock"); s.add_argument("--date"); s.add_argument("--label"); s.add_argument("--yes", action="store_true")
    s = add("publish"); s.add_argument("--service", choices=SERVICES + ("all",)); s.add_argument("--upload", choices=SERVICES)
    s.add_argument("--sandbox", action="store_true"); s.add_argument("--repo-name")
    s = add("config"); s.add_argument("--provider", default="none")
    s = add("wisdom"); s.add_argument("--seed", type=int, help="a whole number; default: today's date as YYYYMMDD")
    s.add_argument("--about", default="", help="only sayings that contain this word")
    add("runs")
    add("check")
    s = add("hook"); g = s.add_mutually_exclusive_group()
    g.add_argument("--install", action="store_true"); g.add_argument("--remove", action="store_true")
    return ap


def main(argv: list[str] | None = None, transport=None, http=None, env=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in COMMANDS and not argv[0].startswith("-"):
        argv = ["build", *argv]                       # python -m kp26kit wizard "an idea"
    a = _parser().parse_args(argv)
    root = Path(a.root)
    try:
        cfg = load_config(root, env)
    except ConfigError as e:
        print(f"[WIZARD ERROR: {e}] Working in local manual mode.")
        cfg = {"provider": "none"}
    for item in cfg.get("ignored") or []:
        print(f"[WIZARD: ignored a setting in this project's wizard_config.json: {item}]")

    if a.cmd == "init":
        target = Path(a.dir) if a.dir else root
        name = _need(a.name, "What are we building today? (project name)")
        if not name:
            print("A project needs a name: python -m kp26kit wizard init --name \"...\" --domain community")
            return 2
        domain = _need(a.domain, f"Domain ({', '.join(sorted(DOMAINS))})", "other")
        try:
            r = init_project(target, name, domain, hypothesis=_need(a.hypothesis, "What do you expect to find? (may be left empty)"),
                             question=a.question, freeze_date=a.freeze_date, author=a.author, orcid=a.orcid, licence=a.licence)
        except ValueError as e:
            print(f"Not created: {e}")
            return 2
        print(f"Project ready in {r['root']}: {len(r['created'])} file(s) created, {len(r['kept'])} kept as they were.")
        for k in r["kept"]:
            print(f"  kept     {k}")
        print("Next: fill in PLAN.md, then: python -m kp26kit wizard advise")
        return 0

    if a.cmd == "otla":
        problem = _need(a.problem, "What problem did you notice? (in your own words)")
        if not problem:
            print("Describe the problem: python -m kp26kit wizard otla \"stray dogs near the market are hungry\"")
            return 2
        r = start_otla(Path(a.dir) if a.dir else root, problem, place=a.place, name=a.name, author=a.author, orcid=a.orcid,
                       cfg=cfg, transport=transport, confirm=_yes)
        if r["banner"]:
            print(r["banner"])
        print(f"Otla project ready in {r['root']}: {len(r['created'])} file(s) created.")
        print("Next: talk to the people affected, fill in 'The people' in PLAN.md, and read COUNTING.md before the first walk.")
        if r["ideas"]:
            print("An AI model added report/OTLA_IDEAS.md. It is unverified brainstorming: ideas, not findings.")
        return 0

    if a.cmd == "ask":
        r = ask(root, a.question, cfg, transport, _yes, k=a.k)
        if r["banner"]:
            print(r["banner"])
        if r["answer"]:
            print(r["answer"].strip() + "\n\nSOURCES")
        print(knowledge.format_passages(r["passages"]))
        return 0 if r["passages"] else 1

    if a.cmd == "advise":
        findings = advise(root)
        print(format_board(findings) if a.board else format_findings(findings))
        if a.ai:
            if cfg.get("provider", "none") == "none":
                print("\n[WIZARD: no AI model is configured. The list above is the complete advice.]")
            else:
                found = knowledge.search(" ".join(f.message for f in findings[:5]), k=3, root=root)
                text = prompt("advise", findings="\n".join(str(f) for f in findings), knowledge=knowledge.format_passages(found))
                if not confirm_cloud(cfg, _yes, print, text):
                    return 1 if a.strict and any(f.level == "FAIL" for f in findings) else 0
                res = complete(cfg, system_prompt(), text, transport)
                print("\n" + (("ADVICE FROM THE AI MODEL (advisory only; the list above is what was actually checked)\n" + res.text.strip())
                              if res.ok else res.banner()))
        return 1 if a.strict and any(f.level == "FAIL" for f in findings) else 0

    if a.cmd == "build":
        r = build(root, a.idea, cfg, transport, confirm_cloud_call=_yes, confirm_run=(lambda q: True) if a.run else _yes)
        if r.banner:
            print(r.banner)
        for name, f in r.rule_findings:
            print(f"  {name}: {f}")
        print(r.message)
        if r.notes:
            print("\nNOTES FROM THE MODEL (unverified):\n" + r.notes)
        print(f"\nRESULT: mode={r.mode}, rounds={r.rounds}, tests={r.tests}, verified={'yes' if r.ok else 'NO'}")
        return 0 if r.ok else 1

    if a.cmd == "audit":
        r = audit(root, a.file, cfg, transport, _yes)
        print(f"FIXED RULES: {len(r['rules'])} finding(s)")
        for f in r["rules"]:
            print(f"  {f}")
        if r["banner"]:
            print(r["banner"])
        if r["review"]:
            print("\nAI REVIEW (advisory; check each point yourself)\n" + r["review"].strip())
        return 1 if any(f.level == "BLOCK" for f in r["rules"]) else 0

    if a.cmd == "lock":
        if not a.yes and not _yes("Freeze PLAN.md, study.yaml, src/ and tests/ now? After this, any change is a deviation."):
            print("Not frozen. Nothing was changed.")
            return 1
        unfilled = [f for f in advise(root) if "unfilled" in f.message]
        if unfilled:
            print(f"WARNING: {unfilled[0].message} A frozen plan with blanks cannot be completed later without a deviation.")
            if not a.yes and not _yes("Freeze anyway?"):
                print("Not frozen. Nothing was changed.")
                return 1
        try:
            d = lock(root, a.date, a.label)
        except (LockRefused, ValueError) as e:
            print(f"Not frozen: {e}")
            return 1
        print(f"FROZEN {len(d['files'])} file(s) on {d['frozen_on']}; master seed {d['master_seed']}")
        print(f"merkle_root {d['merkle_root']}")
        print("Write this merkle_root in your OSF registration or Zenodo record: a lock cannot vouch for itself.")
        print("Next: python -m kp26kit sums .   then   python -m kp26kit wizard publish")
        return 0

    if a.cmd == "publish":
        if a.service and not a.upload:
            print(guide(a.service))
            if a.service in ("orcid", "all") and (root / "study.yaml").is_file():
                print("ORCID check: " + check_orcid(root)["message"])
            return 0
        blockers, _ = preflight(root)
        if blockers:
            print("NOT READY TO PUBLISH. Nothing was prepared or uploaded.")
            for b in blockers:
                print(f"  - {b}")
            print("Details: python -m kp26kit wizard advise")
            return 1
        try:
            if not a.upload:
                kit = prepare(root)
                print(f"Prepared publish/ ({kit['files']} files in the package). Nothing was uploaded.")
                print(f"  package   {kit['zip']}\n  sha256    {kit['sha256']}\n  merkle    {kit['merkle_root']}")
                print(f"  OSF text  {kit['osf_text']}\n  steps     {kit['steps']}")
                print("Next: read publish/PUBLISHING_STEPS.md, or: python -m kp26kit wizard publish --service github")
                return 0
            if a.upload == "orcid":
                r = check_orcid(root)
                print(r["message"] + "\nORCID has no upload step. See: python -m kp26kit wizard publish --service orcid")
                return 0 if r["ok"] else 1
            if a.upload == "github":
                r = upload_github(root, env, http, _typed, a.repo_name)
            elif a.upload == "osf":
                r = upload_osf(root, env, http, _typed)
            else:
                r = upload_zenodo(root, env, http, _typed, a.sandbox)
        except PublishRefused as e:
            print(str(e))
            return 1
        print(f"DONE ({r['service']}): {r['url']}")
        for cmd in r.get("git", []):
            print("  " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
        print("Next: " + r["next"])
        return 0

    if a.cmd == "wisdom":
        seed = a.seed if a.seed is not None else wisdom_mod.today_seed()
        saying = wisdom_mod.pick(seed, a.about)
        if saying is None:
            print(f"No saying in the books contains {a.about!r}." if a.about else "The books are not installed with this copy of kp26kit.")
            return 1
        print(f"{saying}\n\n(seed {seed}; another one: python -m kp26kit wizard wisdom --seed {seed + 1})")
        return 0

    if a.cmd == "runs":
        r = runs(root)
        print(format_runs(r))
        return 1 if r["problems"] else 0

    if a.cmd == "check":
        ok, text = hook_mod.check(root)
        print(text)
        return 0 if ok else 1

    if a.cmd == "hook":
        try:
            if a.install:
                p = hook_mod.install(root)
                print(f"Installed {p}. Before every commit git now runs: python -m kp26kit wizard check")
                print("It only reads the project. To skip it once: git commit --no-verify. To remove it: wizard hook --remove")
            elif a.remove:
                print("Removed the kp26kit pre-commit check." if hook_mod.remove(root) else "There was no pre-commit hook to remove.")
            else:
                print(f"kp26kit pre-commit check: {hook_mod.status(root)}. Use --install or --remove.")
        except hook_mod.HookRefused as e:
            print(f"Not done: {e}")
            return 1
        return 0

    if a.cmd == "config":
        try:
            p = write_config_template(root, a.provider)
        except (FileExistsError, ConfigError) as e:
            print(str(e))
            return 1
        print(f"Wrote {p} (provider: {a.provider}) and made sure .gitignore lists it.")
        print("For Claude: set the ANTHROPIC_API_KEY environment variable. Never put a key in a file that could be committed.")
        print("A project's file may only choose the provider and model. Addresses, key settings and switching redaction")
        print("off are read only from your own file, ~/.kp26kit/wizard_config.json, so a downloaded project cannot change them.")
        return 0
    return 2
