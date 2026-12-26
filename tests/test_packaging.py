"""Packaging guards for publishing on PyPI.

These tests keep the release pipeline honest: the version must be a clean
PEP 440 version PyPI will accept (no local ``+fixes`` segment), the code and
pyproject versions must agree, and the publish workflow must keep using
Trusted Publishing (OIDC) rather than a stored PyPI token.

Parsed with regex rather than tomllib so the tests also run on Python 3.10.
"""

from __future__ import annotations

import re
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


def test_publish_workflow_tests_and_checks_before_upload() -> None:
    workflow = (ROOT / ".github" / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "pytest" in workflow
    assert "python -m build" in workflow
    assert "twine check" in workflow
    assert 'tags: ["v*.*.*"]' in workflow
