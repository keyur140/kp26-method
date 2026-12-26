# Publishing kp26kit

`kp26kit` is published on [PyPI](https://pypi.org/project/kp26kit/), so anyone can install it with a plain:

```bash
pip install kp26kit
```

The first release there is 1.2.4 (26 December 2026). PyPI is the only package index. GitHub Packages has no
registry for Python packages ([supported formats](https://docs.github.com/en/packages/learn-github-packages/introduction-to-github-packages)),
so the upload step that 1.2.4 and 1.2.5 had for it failed both times, and it was removed.

## How publishing works

`.github/workflows/publish.yml` runs on every `v*.*.*` tag. It:

1. Runs the full test suite (`pytest`).
2. Checks that the tag matches the version in `pyproject.toml` (for example `v1.2.5` and `1.2.5`).
3. Builds the sdist and the wheel (`python -m build`) and checks them (`twine check`).
4. Publishes to PyPI with **Trusted Publishing** (OIDC through `pypa/gh-action-pypi-publish`, `id-token: write`, GitHub
   environment `pypi`). No PyPI token is stored anywhere.

The workflow can also be run by hand (Actions, Publish kp26kit, Run workflow). A manual run is **build-only** unless
`pypi` is chosen: it rehearses the tests and the build and uploads nothing.

The GitHub release with the package zip and its signed build attestation is a separate workflow,
`.github/workflows/release.yml`. It does not start from a tag; it is run by hand from the Actions tab.

## The PyPI set-up (done on 26 December 2026)

PyPI trusts exactly this publisher. If one of these names changes, change it on PyPI too, or the upload is refused:

- PyPI project name: `kp26kit`
- Owner: `keyur140`
- Repository name: `kp26-method`
- Workflow name: `publish.yml`
- Environment name: `pypi`

Optional: add required reviewers to the environment `pypi` (repository Settings, Environments), so that a person
approves each upload.

## A new release

1. Raise the version in `pyproject.toml` and `src/kp26kit/__init__.py`, renew the freeze
   (`python tools/refreeze.py VERSION DATE`), add a CHANGELOG entry, and write the checksum list last.
2. Rehearse: run the workflow by hand as `build-only`.
3. Merge, then tag the merged commit `vVERSION`.
4. Check that <https://pypi.org/project/kp26kit/> shows the version and that `pip install kp26kit==VERSION` works in a
   clean environment.

## Version rules

- Versions must be clean PEP 440 versions. PyPI rejects local versions such
  as `1.2.3+fixes`, which is why the first release there is `1.2.4`.
- Keep `pyproject.toml` `version` and `kp26kit.__version__`
  (`src/kp26kit/__init__.py`) identical: `tests/test_packaging.py` enforces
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
