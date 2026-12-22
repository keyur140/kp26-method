# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Command line: python -m kp26kit <command> ...

  seed     MASTER STREAM...            print a sub-seed (MASTER may be a date: 2026-10-25)
  sums     [ROOT] [--out FILE]          write the checksum file for every tracked file
  verify   [ROOT] [--sums FILE] [--strict]   check every fingerprint (exit 1 on any problem)
  merkle   [ROOT] [--sums FILE] [--rule kp26-v2|kp26-v1]   print the Merkle root of a checksum file
  freeze   LOCK --label L --date D PATH... [--watch GLOB...]   freeze files; report later additions under GLOB
  status   LOCK [--root ROOT]           print MATCHES_FREEZE or DEVIATION_FROM_FREEZE (exit 1 on deviation)
  numcheck TEXTFILE VALUESFILE [--allow TOKEN...]  numbers in TEXTFILE must come from VALUESFILE (JSON list)
  render   TEMPLATE FACTS.json OUT      fill {{fact:spec}} placeholders; writes OUT and OUT.trace.json
  check-report OUT FACTS.json [--allow TOKEN...]   every number traced to its fact and unchanged
  sri      FILE...                      print Subresource Integrity values (sha384)
  precache OUT FILE... [--root R] [--base-url U]   write a fingerprinted offline precache manifest
  release  OUT VERSION FILE... [--root R]   write an offline-app release manifest (files, digest)
  check-release MANIFEST [--root R]     check an update before switching to it (exit 1 on any problem)
  wizard   COMMAND ...                  the optional KP26 Wizard: init, otla, ask, advise, build, audit, lock,
                                        publish, config (python -m kp26kit wizard --help)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .freeze import MATCHES, freeze, status
from .hashing import BadSums, merkle_root, merkle_root_paths, read_sums, verify_sums, write_sums
from .numcheck import number_check
from .paths import UnsafePath, safe_path
from .report import check_report, render
from .seeds import master_seed_from_date, sub_seed
from .web import check_release, release_manifest, sri, write_precache_manifest


def _name(text: str) -> str:
    """A file name typed on the command line, in the plain form the toolkit records: a\\b or ./a/b -> a/b."""
    text = text.replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text


def _master(text: str) -> int:
    return master_seed_from_date(text) if "-" in text else int(text)


def main(argv: list[str] | None = None) -> int:
    """Run one command. A refused path, a damaged list or an unreadable file ends with one plain line and exit 2."""
    try:
        return _main(argv)
    except (UnsafePath, BadSums) as e:
        print(f"REFUSED: {e}")
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"ERROR: {type(e).__name__}: {e}")
    return 2


def _main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    if args and args[0] == "wizard":
        # Imported only here: the core commands below never load the Wizard, an AI client or the network.
        from .wizard.cli import main as wizard_main
        return wizard_main(args[1:])
    ap = argparse.ArgumentParser(prog="kp26kit", description="Reference toolkit for the KP26 Method.\n\n" + __doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"kp26kit {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("seed"); s.add_argument("master"); s.add_argument("stream", nargs="*")
    s.add_argument("--bits", type=int, default=32)
    s = sub.add_parser("sums"); s.add_argument("root", nargs="?", default=".")
    s.add_argument("--out", default="SHA256SUMS.txt")
    s = sub.add_parser("verify"); s.add_argument("root", nargs="?", default=".")
    s.add_argument("--sums", default="SHA256SUMS.txt"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("merkle"); s.add_argument("root", nargs="?", default=".")
    s.add_argument("--sums", default="SHA256SUMS.txt")
    s.add_argument("--rule", default="kp26-v2", choices=["kp26-v2", "kp26-v1"])
    s = sub.add_parser("freeze"); s.add_argument("lock"); s.add_argument("paths", nargs="+")
    s.add_argument("--label", required=True); s.add_argument("--date", required=True)
    s.add_argument("--master-seed", type=int); s.add_argument("--root", default=".")
    s.add_argument("--watch", nargs="*", default=[])
    s = sub.add_parser("status"); s.add_argument("lock"); s.add_argument("--root", default=".")
    s = sub.add_parser("numcheck"); s.add_argument("text"); s.add_argument("values")
    s.add_argument("--allow", nargs="*", default=[])
    s = sub.add_parser("render"); s.add_argument("template"); s.add_argument("facts"); s.add_argument("out")
    s = sub.add_parser("check-report"); s.add_argument("out"); s.add_argument("facts")
    s.add_argument("--allow", nargs="*", default=[])
    s = sub.add_parser("sri"); s.add_argument("files", nargs="+")
    s = sub.add_parser("precache"); s.add_argument("out"); s.add_argument("files", nargs="+")
    s.add_argument("--root", default="."); s.add_argument("--base-url", default="/")
    s = sub.add_parser("release"); s.add_argument("out"); s.add_argument("version"); s.add_argument("files", nargs="+")
    s.add_argument("--root", default=".")
    s = sub.add_parser("check-release"); s.add_argument("manifest"); s.add_argument("--root", default=".")

    a = ap.parse_args(argv)
    if a.cmd == "seed":
        print(sub_seed(_master(a.master), *a.stream, bits=a.bits))
    elif a.cmd == "sums":
        n = len(write_sums(a.root, a.out))
        print(f"wrote {a.out} ({n} files)")
    elif a.cmd == "verify":
        problems = verify_sums(a.root, a.sums, strict=a.strict)
        for p in problems:
            print(p)
        print("VERIFIED" if not problems else f"FAILED ({len(problems)} problem(s))")
        return 1 if problems else 0
    elif a.cmd == "merkle":
        sums = read_sums(Path(a.root) / a.sums)
        print(merkle_root_paths(sums) if a.rule == "kp26-v2" else merkle_root(sums[k] for k in sorted(sums)))
    elif a.cmd == "freeze":
        d = freeze(a.root, [_name(x) for x in a.paths], a.lock, a.label, a.date, a.master_seed, a.watch)
        print(f"froze {len(d['files'])} file(s) into {a.lock}; merkle_root {d['merkle_root']}")
    elif a.cmd == "status":
        state, changes = status(a.root, a.lock)
        for c in changes:
            print(c)
        print(state)
        return 0 if state == MATCHES else 1
    elif a.cmd == "numcheck":
        bad = number_check(Path(a.text).read_text(encoding="utf-8"),
                           json.loads(Path(a.values).read_text(encoding="utf-8")), a.allow)
        for b in bad:
            print(f"UNVERIFIED NUMBER {b}")
        print("ALL NUMBERS COMPUTED" if not bad else f"FAILED ({len(bad)} number(s) not computed)")
        return 1 if bad else 0
    elif a.cmd == "render":
        facts = json.loads(Path(a.facts).read_text(encoding="utf-8"))
        text, trace = render(Path(a.template).read_text(encoding="utf-8"), facts)
        Path(a.out).write_text(text, encoding="utf-8", newline="\n")
        Path(a.out + ".trace.json").write_text(json.dumps(trace, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {a.out} with {len(trace)} traced number(s)")
    elif a.cmd == "check-report":
        facts = json.loads(Path(a.facts).read_text(encoding="utf-8"))
        trace = json.loads(Path(a.out + ".trace.json").read_text(encoding="utf-8"))
        problems = check_report(Path(a.out).read_text(encoding="utf-8"), trace, facts, a.allow)
        for p in problems:
            print(p)
        print("EVERY NUMBER TRACED" if not problems else f"FAILED ({len(problems)} problem(s))")
        return 1 if problems else 0
    elif a.cmd == "sri":
        for f in a.files:
            print(f"{sri(f)}  {f}")
    elif a.cmd == "precache":
        d = write_precache_manifest(a.root, [_name(x) for x in a.files], _name(a.out), a.base_url)
        print(f"wrote {a.out} ({len(d['entries'])} entries); merkle_root {d['merkle_root']}")
    elif a.cmd == "release":
        d = release_manifest(a.root, [_name(x) for x in a.files], a.version)
        safe_path(a.root, _name(a.out)).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {a.out}: version {d['version']}, {len(d['files'])} files, digest {d['digest']}")
    elif a.cmd == "check-release":
        problems = check_release(a.root, json.loads((Path(a.root) / a.manifest).read_text(encoding="utf-8")))
        for p in problems:
            print(p)
        print("SAFE TO SWITCH" if not problems else f"KEEP THE OLD VERSION ({len(problems)} problem(s))")
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
