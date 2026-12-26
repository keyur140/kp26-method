"""Packaging guards for publishing on PyPI.

These tests keep the release pipeline honest: the version must be a clean
PEP 440 version PyPI will accept (no local ``+fixes`` segment), every page
must name the same version, the page on PyPI must work there, and the publish
workflow must keep using Trusted Publishing (OIDC) rather than a stored PyPI
token, started by hand on a release tag.

Parsed with regex rather than tomllib so the tests also run on Python 3.10.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import kp26kit

ROOT = Path(__file__).resolve().parents[1]


def _project_field(field: str) -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(rf'^{field} = "([^"]+)"', text, flags=re.MULTILINE)
    assert match, f"{field} not found in pyproject.toml"
    return match.group(1)


def test_package_name_and_version_are_publishable() -> None:
    assert _project_field("name") == "kp26kit"
    version = _project_field("version")
    # PyPI rejects local version segments such as 1.2.3+fixes.
    assert "+" not in version
    assert re.fullmatch(r"\d+\.\d+\.\d+([abrc]|\.post|\.dev)?\d*", version)


def test_code_version_matches_pyproject() -> None:
    assert kp26kit.__version__ == _project_field("version")


def test_publish_workflow_uses_trusted_publishing() -> None:
    workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "pypa/gh-action-pypi-publish" in workflow
    assert "id-token: write" in workflow
    assert "environment:" in workflow and "name: pypi" in workflow
    # No long-lived PyPI token should be wired into the workflow.
    assert "PYPI_API_TOKEN" not in workflow
    assert "password:" not in workflow


def test_nothing_uploads_to_or_promises_github_packages() -> None:
    # It has no registry for Python packages: the step failed for 1.2.4 and 1.2.5, and each run ended red.
    workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "pkg.github.com" not in workflow
    assert "packages: write" not in workflow
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "published on PyPI and GitHub Packages" not in readme


def test_publish_workflow_uploads_the_tested_build_by_hand_from_the_release_tag() -> None:
    workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "python -m build" in workflow and "twine check --strict" in workflow
    assert "pytest -q -o pythonpath=" in workflow            # the tests see the installed package, not src/
    upload = workflow[workflow.index("  publish-pypi:"):]
    assert "needs: [build, try]" in upload
    assert "if: github.event_name == 'workflow_dispatch' && inputs.target == 'pypi'" in upload
    assert '"$GITHUB_REF" = "refs/tags/v$version"' in upload
    # A tag alone must not upload: 1.2.4 and 1.2.5 went out that way, without the package zip of a release.
    assert "tags:" not in workflow


def test_every_page_names_the_version_of_the_code() -> None:
    """1.2.5 went out with v1.2.3 on its front page and in CITATION.cff, and with an old root on the rerun page."""
    version = kp26kit.__version__
    root = json.loads((ROOT / "freeze" / "FREEZE.json").read_text(encoding="utf-8"))["merkle_root"]
    expected = {
        "README.md": [f"The latest release is {version} (", f"badge/release-v{version}-", f"kp26-method-v{version}.zip"],
        "CITATION.cff": [f"\nversion: {version}\n"],
        "CHANGELOG.md": [f"\n## {version} ("],
        f".github/release-notes/v{version}.md": [f"v{version}"],
        "docs/OUTSIDE_RERUN.md": [f"--branch v{version} ", f"of v{version} should be", root],
        "wiki/Rerun-it-yourself.md": [f"--branch v{version} "],
        "freeze/FREEZE.json": [f'"label": "KP26 Method v{version}"'],
    }
    missing = [f"{page}: {text!r}" for page, texts in expected.items() for text in texts
               if text not in (ROOT / page).read_text(encoding="utf-8")]
    assert not missing


PAGE = (ROOT / "docs" / "PYPI.md").read_text(encoding="utf-8")


def test_the_page_on_pypi_works_outside_this_repository() -> None:
    """The page of 1.2.5 was the README: 23 dead links, three missing pictures, four diagrams shown as code."""
    assert _project_field("readme") == "docs/PYPI.md"
    links = re.findall(r"\]\(([^)\s]+)\)", PAGE) + re.findall(r'(?:href|src)="([^"]+)"', PAGE)
    assert links and all(link.startswith("https://") for link in links)
    assert "```mermaid" not in PAGE
    here = re.findall(r"https://github\.com/keyur140/kp26-method/(?:blob|tree)/main/([^)#\s]+)", PAGE)
    assert here and [name for name in here if not (ROOT / name).exists()] == []


def test_the_commands_on_the_page_do_what_it_says(tmp_path: Path) -> None:
    block = next(b for b in re.findall(r"```bash\n(.*?)```", PAGE, flags=re.DOTALL) if "PLAN.md" in b)
    env = {**os.environ, "PYTHONPATH": str(Path(kp26kit.__file__).parents[1])}

    def run(arguments: list[str]) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, *arguments], cwd=tmp_path, env=env, capture_output=True, text=True)

    said = []
    for line in block.splitlines():
        command, _, comment = line.partition("   # ")
        words = shlex.split(command)
        if words[0] == "echo":
            (tmp_path / words[-1]).write_text(words[1] + "\n", encoding="utf-8")
            continue
        assert words[:3] == ["python", "-m", "kp26kit"]
        done = run(words[1:])
        assert done.returncode == 0, done.stdout + done.stderr
        if comment := comment.strip():
            said.append(comment.split(",")[0])
            assert said[-1] in done.stdout
    assert said == ["MATCHES_FREEZE", "1732926988", "wrote SHA256SUMS.txt", "VERIFIED"]

    (tmp_path / "PLAN.md").write_text("Prediction: the coin is loaded.\n", encoding="utf-8")
    done = run(["-m", "kp26kit", "status", "freeze/FREEZE.json"])
    assert done.returncode == 1 and done.stdout.split("\n")[:2] == ["CHANGED  PLAN.md", "DEVIATION_FROM_FREEZE"]
    assert "`CHANGED  PLAN.md` and `DEVIATION_FROM_FREEZE`" in PAGE

    code = re.search(r"```python\n(.*?)```", PAGE, flags=re.DOTALL).group(1)
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        exec(code, {})
    assert printed.getvalue().strip() == re.search(r"# (\d+)\n", code).group(1)
