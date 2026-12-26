# Publishing kp26kit

`kp26kit` is published to **PyPI first** — that is the channel with the best
adoption, because anyone can install it with a plain:

```bash
pip install kp26kit
```

The same distributions are also published to **GitHub Packages** for users who
prefer to stay inside GitHub. Installing from GitHub Packages needs an index
URL and a token, so it is the secondary channel:

```bash
pip install --index-url https://pypi.pkg.github.com/keyur140/simple/ kp26kit
```

(GitHub Packages requires authentication even for public packages; use a
personal access token with `read:packages` as the password.)

## How publishing works

`.github/workflows/publish.yml` runs on every `v*.*.*` tag. It:

1. Runs the full test suite (`pytest`).
2. Checks the tag matches the version in `pyproject.toml` (`v1.2.4` ↔ `1.2.4`).
3. Builds the sdist and wheel (`python -m build`) and validates them
   (`twine check`).
4. Publishes to PyPI using **Trusted Publishing** (OIDC via
   `pypa/gh-action-pypi-publish`, `id-token: write`, GitHub environment
   `pypi`). No PyPI token is stored anywhere.
5. Publishes the same files to GitHub Packages with the workflow's
   `GITHUB_TOKEN` (`packages: write`).

The workflow can also be run manually (Actions → Publish kp26kit → Run
workflow). Manual runs default to **build-only**, which rehearses tests and
the build without uploading anything. Choose `pypi`, `github-packages` or
`both` to upload from a manual run.

## One-time setup before the first release (required)

`kp26kit` does not exist on PyPI yet, and no credentials are stored in this
repository, so the first publish cannot happen until the project owner does
this once. **Do not push a `v*.*.*` tag before this is done** — the PyPI job
would fail authentication.

1. Create / sign in to a PyPI account at <https://pypi.org> and enable
   two-factor authentication (required for publishing).
2. Go to PyPI → Your account → Publishing → **Add a pending publisher**
   (<https://pypi.org/manage/account/publishing/>) and enter exactly:
   - PyPI project name: `kp26kit`
   - Owner: `keyur140`
   - Repository name: `kp26-method`
   - Workflow name: `publish.yml`
   - Environment name: `pypi`
3. In this GitHub repository, check Settings → Environments: an environment
   named `pypi` will be created by the first run; optionally add required
   reviewers there so a human approves each PyPI upload.
4. Rehearse: Actions → Publish kp26kit → Run workflow → `build-only`.
   Confirm tests, build and `twine check` pass.
5. Release: merge the publishing branch, then tag and push:

   ```bash
   git tag v1.2.4
   git push origin v1.2.4
   ```

   The tag also triggers the existing GitHub Release workflow
   (`.github/workflows/release.yml`).
6. Verify:
   - <https://pypi.org/project/kp26kit/> shows 1.2.4 and
     `pip install kp26kit==1.2.4` works in a clean environment.
   - The package appears under the repository's Packages / the owner's
     GitHub Packages, linked to this repository.

After the first successful upload the pending publisher becomes a normal
Trusted Publisher; later releases need only a version bump, a changelog
entry and a tag.

## Version rules

- Versions must be clean PEP 440 versions. PyPI rejects local versions such
  as `1.2.3+fixes`, which is why the first publishable release is `1.2.4`.
- Keep `pyproject.toml` `version` and `kp26kit.__version__`
  (`src/kp26kit/__init__.py`) identical — `tests/test_packaging.py` enforces
  this, along with the Trusted Publishing wiring.
- A version already uploaded to PyPI can never be reused or replaced; fix
  mistakes with a new patch version.

## Local rehearsal

```bash
python -m pip install build twine pytest
python -m pytest -q
python -m build
python -m twine check dist/*
```
