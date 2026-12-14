# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard check` and `wizard hook`: run the health check before every commit.

check(root) is `wizard advise` reduced to a yes or no: it reads only, and it fails if any finding is a FAIL
(a broken freeze, a file that no longer matches its fingerprint, a hand-edited number, a secret, no tests).
install(root) writes one small file, .git/hooks/pre-commit, that runs that check. It is the only thing the
Wizard ever writes inside .git, it happens only when the person runs `wizard hook --install`, and it refuses
to replace a hook it did not write. Git lets anyone skip a hook with `git commit --no-verify`: the hook is a
reminder for an honest person, not a lock against a dishonest one.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from .advise import advise, summary

MARKER = "# kp26kit pre-commit check"
UNSAFE_IN_PATH = set('"$`\\\n\r')


class HookRefused(RuntimeError):
    pass


def check(root: str | Path = ".") -> tuple[bool, str]:
    """(ok, text). ok is False when the health check has anything to fix."""
    findings = advise(root)
    fails = [f for f in findings if f.level == "FAIL"]
    lines = [str(f) for f in fails]
    lines.append(("KP26 CHECK FAILED: " if fails else "KP26 CHECK PASSED: ") + summary(findings) + ".")
    if fails:
        lines.append("Fix the lines above, or see them all with: python -m kp26kit wizard advise")
        lines.append("If the change is intended, write it in DEVIATIONS.md. To commit anyway: git commit --no-verify")
    return not fails, "\n".join(lines)


def _hook_path(root: str | Path) -> Path:
    git = Path(root) / ".git"
    if git.is_symlink() or not git.is_dir():
        raise HookRefused(f"{Path(root)} is not the top folder of a git repository (no .git folder here).")
    hooks = git / "hooks"
    if hooks.is_symlink():
        raise HookRefused(".git/hooks is a link to another place. Nothing was written.")
    return hooks / "pre-commit"


def script(python: str | None = None) -> str:
    python = python or sys.executable
    if not python or UNSAFE_IN_PATH & set(python):
        raise HookRefused(f"The path of this Python cannot be written safely into a hook: {python!r}")
    return ("#!/bin/sh\n"
            f"{MARKER} (installed by: python -m kp26kit wizard hook --install)\n"
            "# It only reads the project. Remove it with: python -m kp26kit wizard hook --remove\n"
            f'exec "{python}" -m kp26kit wizard check --root "$(git rev-parse --show-toplevel)"\n')


def is_ours(path: Path) -> bool:
    try:
        return path.is_file() and not path.is_symlink() and MARKER in path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def status(root: str | Path = ".") -> str:
    p = _hook_path(root)
    if is_ours(p):
        return "installed"
    return "another hook is there" if (p.exists() or p.is_symlink()) else "not installed"


def install(root: str | Path = ".", python: str | None = None) -> Path:
    p = _hook_path(root)
    if (p.exists() or p.is_symlink()) and not is_ours(p):
        raise HookRefused(".git/hooks/pre-commit already exists and was not written by kp26kit. Nothing was changed. "
                          "Add this line to it yourself: python -m kp26kit wizard check")
    text = script(python)
    p.parent.mkdir(exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    os.chmod(p, 0o755)
    return p


def remove(root: str | Path = ".") -> bool:
    p = _hook_path(root)
    if not (p.exists() or p.is_symlink()):
        return False
    if not is_ours(p):
        raise HookRefused(".git/hooks/pre-commit was not written by kp26kit. Nothing was changed.")
    p.unlink()
    return True
