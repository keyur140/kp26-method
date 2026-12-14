# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Keep AI-written text away from the truth engine (Wizard trap 1: blind trust).

safe_write()   the only way the Wizard saves AI output. It writes inside src/, tests/, report/ or notebooks/
               of the project and nowhere else. Lock files, checksum files, freeze/, .git, CI workflows, the
               Wizard's own log and its config are refused, and so is any path that leaves the project folder.
rule_audit()   fixed checks on a piece of code, with no AI involved: writes to freeze or checksum files, calls
               to kp26kit.freeze / write_sums, eval/exec, shell commands, network use, path traversal, typed
               seeds. A BLOCK finding stops the Wizard from saving the code at all.

rule_audit() reads the code twice: line by line with fixed patterns, and as a syntax tree, which also sees
renamed imports (`import subprocess as sp`, `from os import system`), `getattr(os, "sys" + "tem")`-style
look-ups, `importlib`, `ctypes` and the `builtins` module. Code that does not parse is refused.

These are screens. They catch the plain cases and make the rule visible; they are not a sandbox. Read
AI-written code before running it, and run it where it can do no harm.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

from ..hashing import sha256_file

ALLOWED_PREFIXES = ("src/", "tests/", "report/", "notebooks/")
PROTECTED_NAMES = re.compile(r"(?i)(^|/)(freeze\.json|lock\.json|sha256sums[^/]*|manifest_sha256[^/]*|"
                             r"wizard_config\.json|wizard_log\.jsonl|\.env)$")
PROTECTED_PARTS = {"freeze", ".git", ".github", "prereg", "publish"}


class ProtectedPath(PermissionError):
    """AI output was aimed at a file only the person or the kp26kit core may write."""


def check_target(root: str | Path, rel: str) -> Path:
    """Return the resolved path for an allowed AI write, or raise ProtectedPath."""
    root = Path(root).resolve()
    rel = rel.replace("\\", "/").strip()
    if not rel or rel.startswith("/") or re.match(r"^[A-Za-z]:", rel):
        raise ProtectedPath(f"refused: {rel!r} is not a path inside the project")
    target = (root / rel).resolve()
    try:
        inside = target.relative_to(root).as_posix()
    except ValueError:
        raise ProtectedPath(f"refused: {rel!r} leaves the project folder") from None
    if set(Path(inside).parts) & PROTECTED_PARTS or PROTECTED_NAMES.search(inside):
        raise ProtectedPath(f"refused: {inside} belongs to the freeze, checksum or publishing records; "
                            f"AI output may never write it")
    if not inside.startswith(ALLOWED_PREFIXES):
        raise ProtectedPath(f"refused: AI output may only be saved under {', '.join(ALLOWED_PREFIXES)} (got {inside})")
    return target


def safe_write(root: str | Path, rel: str, text: str) -> str:
    """Save AI-written text to an allowed place and return its SHA-256 (computed by the core, not the AI)."""
    target = check_target(root, rel)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8", newline="\n")
    return sha256_file(target)


@dataclass(frozen=True)
class RuleFinding:
    level: str      # "BLOCK" or "WARN"
    line: int
    rule: str
    detail: str

    def __str__(self) -> str:
        return f"{self.level:5} line {self.line}: {self.rule}: {self.detail}"


_RULES = [
    ("BLOCK", "truth-engine", re.compile(r"(?i)(?=.*(?:freeze|lock|sha256sums|manifest_sha256))"
                                         r"(?=.*(?:\bopen\s*\(|write|dump|touch\s*\(|rename|replace\s*\(|unlink|copy|move))"),
     "writes to a lock, freeze or checksum file; only the person, through the kp26kit core, may do that"),
    ("BLOCK", "truth-engine", re.compile(r"\b(?:kp26kit\.)?(?:write_sums|refreeze)\s*\(|(?<![\w.])freeze\s*\(|kp26kit\.freeze\.freeze\s*\("),
     "calls the freeze or checksum writer; only the person runs those"),
    ("BLOCK", "dynamic-code", re.compile(r"(?<![\w.])(?:eval|exec|compile|__import__)\s*\("),
     "runs text as code"),
    ("BLOCK", "shell", re.compile(r"\bos\.(?:system|popen|exec\w*|spawn\w*)\s*\(|\bsubprocess\b|\bpty\b"),
     "starts another program"),
    ("BLOCK", "delete", re.compile(r"\bshutil\.rmtree\s*\(|\bos\.(?:remove|unlink|rmdir|removedirs)\s*\("),
     "deletes files"),
    ("WARN", "network", re.compile(r"\b(?:urllib|requests|httpx|http\.client|socket|ftplib|smtplib)\b"),
     "uses the network; analysis code should read local, fingerprinted data"),
    ("WARN", "path", re.compile(r"\.\.[/\\]|[\"'](?:/(?:etc|home|root|usr|var|tmp)/|[A-Za-z]:\\\\)|expanduser|\bos\.environ\b"),
     "reaches outside the project folder or reads the environment"),
    ("WARN", "seed", re.compile(r"\b(?:random|np\.random|numpy\.random|torch)\.(?:seed|manual_seed)\s*\(\s*\d+\s*\)|"
                               r"\bRandom\s*\(\s*\d+\s*\)|default_rng\s*\(\s*\d+\s*\)"),
     "a seed typed by hand; derive it with kp26kit.sub_seed(master, \"stream\")"),
    ("WARN", "unseeded", re.compile(r"\bRandom\s*\(\s*\)|default_rng\s*\(\s*\)|\brandom\.(?:random|randint|choice|shuffle|gauss|sample)\s*\("),
     "randomness without a derived seed; a rerun would give different numbers"),
    ("WARN", "time", re.compile(r"\b(?:datetime\.now|datetime\.today|date\.today|time\.time)\s*\("),
     "uses the clock; results that depend on it cannot be rerun to the same bytes"),
]


_BLOCK_MODULES = {"subprocess": "starts another program", "pty": "starts another program",
                  "ctypes": "calls native code, outside every Python-level check",
                  "importlib": "imports modules by name at run time", "builtins": "reaches eval/exec/__import__ indirectly",
                  "runpy": "runs other files as code", "code": "runs text as code", "codeop": "runs text as code",
                  "pickle": "loading a pickle can run code", "marshal": "loading marshalled data can run code",
                  "multiprocessing": "starts other processes"}
_WARN_MODULES = {"socket", "urllib", "http", "requests", "httpx", "ftplib", "smtplib", "ssl", "asyncio", "webbrowser"}
_OS_BLOCK = {"system", "popen", "remove", "unlink", "rmdir", "removedirs", "kill", "fork", "putenv"}
_SHUTIL_BLOCK = {"rmtree", "move"}
_DYNAMIC = {"eval", "exec", "compile", "__import__", "breakpoint"}
_TRUTH = {"freeze", "write_sums", "refreeze"}


def _tree_audit(code: str) -> list[RuleFinding]:
    """Checks on the syntax tree. They see what a line pattern cannot: aliases, from-imports and getattr tricks."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError) as e:
        return [RuleFinding("BLOCK", getattr(e, "lineno", None) or 1, "syntax", "the code does not parse, so it cannot be checked")]
    out = []

    def add(level, node, rule, detail):
        out.append(RuleFinding(level, getattr(node, "lineno", 1), rule, detail))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.level:
                continue
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for full in names:
                top = full.split(".")[0]
                if top in _BLOCK_MODULES:
                    add("BLOCK", node, "import", f"imports {top}: {_BLOCK_MODULES[top]}")
                elif top in _WARN_MODULES:
                    add("WARN", node, "network", f"imports {top}; analysis code should read local, fingerprinted data")
            if isinstance(node, ast.ImportFrom):
                got = {a.name for a in node.names}
                if node.module == "os" and got & (_OS_BLOCK | {n for n in got if n.startswith(("exec", "spawn"))}):
                    add("BLOCK", node, "shell", "imports a function of os that starts programs or deletes files")
                if node.module == "shutil" and got & _SHUTIL_BLOCK:
                    add("BLOCK", node, "delete", "imports a function of shutil that deletes or moves files")
                if (node.module or "").split(".")[0] == "kp26kit" and got & _TRUTH:
                    add("BLOCK", node, "truth-engine", "imports the freeze or checksum writer; only the person runs those")
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and f.attr in _TRUTH:
                # kp26kit.freeze(...), k.write_sums(...): the writer reached through a module or an alias
                add("BLOCK", node, "truth-engine", f"calls .{f.attr}(): the freeze or checksum writer; only the person runs those")
            elif isinstance(f, ast.Name) and f.id in _DYNAMIC:
                add("BLOCK", node, "dynamic-code", f"calls {f.id}(): runs text as code")
            elif isinstance(f, ast.Name) and f.id in ("getattr", "setattr", "delattr"):
                if len(node.args) < 2 or not isinstance(node.args[1], ast.Constant):
                    add("BLOCK", node, "dynamic-code", f"{f.id}() with a computed name can reach any function unseen")
                elif str(node.args[1].value) in _DYNAMIC | _OS_BLOCK | {"__builtins__", "__globals__", "__subclasses__"}:
                    add("BLOCK", node, "dynamic-code", f"{f.id}() reaches {node.args[1].value!r}")
            elif isinstance(f, ast.Name) and f.id in ("globals", "locals", "vars") and not node.args:
                add("WARN", node, "dynamic-code", f"{f.id}() exposes every name; look at how it is used")
        elif isinstance(node, ast.Attribute) and node.attr in ("__builtins__", "__globals__", "__subclasses__", "__bases__",
                                                               "__mro__", "__code__", "__closure__"):
            add("BLOCK", node, "dynamic-code", f"uses {node.attr}, a way around the other checks")
        elif isinstance(node, ast.Name) and node.id == "__builtins__":
            add("BLOCK", node, "dynamic-code", "uses __builtins__, a way around the other checks")
    return out


def rule_audit(code: str) -> list[RuleFinding]:
    """Fixed, AI-free checks: line patterns plus the syntax tree. Comment-only lines are skipped. In line order."""
    out = []
    for n, line in enumerate(code.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        for level, rule, pat, detail in _RULES:
            if pat.search(line):
                out.append(RuleFinding(level, n, rule, detail))
    seen = {(f.level, f.line, f.rule) for f in out}
    out += [f for f in _tree_audit(code) if (f.level, f.line, f.rule) not in seen]
    return sorted(out, key=lambda f: f.line)


def blocked(findings) -> list[RuleFinding]:
    return [f for f in findings if f.level == "BLOCK"]
