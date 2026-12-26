# Publishing kp26kit

`kp26kit` is published on [PyPI](https://pypi.org/project/kp26kit/), so anyone can install it with a plain:

```bash
pip install kp26kit
```

The first release there is 1.2.4 (26 December 2026). PyPI is the only package index. GitHub Packages has no
registry for Python packages ([supported formats](https://docs.github.com/en/packages/learn-github-packages/introduction-to-github-packages)),
so the upload step that 1.2.4 and 1.2.5 had for it failed both times, and it was removed.

## How publishing works

`.github/workflows/publish.yml` runs on every pull request and on `main` when the package changes. It:

1. Builds the source archive and the wheel once, and checks them (`twine check --strict`).
2. Installs that wheel on Python 3.10 to 3.14 and runs all tests against the installed package.

It uploads in one case only: a person runs it by hand (Actions, Publish kp26kit, Run workflow), chooses the **release tag**
under "Use workflow from", and picks `pypi`. Then the build that was just tested goes to PyPI with **Trusted Publishing**
(OIDC through `pypa/gh-action-pypi-publish`, `id-token: write`, GitHub environment `pypi`). No PyPI token is stored
anywhere. The run stops when it is not on the tag of that version, or when PyPI already has the version. A manual run is
**build-only** unless `pypi` is chosen.

The GitHub release, with the package zip, its SHA-256 and a signed build attestation, is made by the workflow
`.github/workflows/release.yml`, also by hand. It makes the tag. Do not make a release or a tag on the website: 1.2.4 and
1.2.5 were made that way and lack the zip and the attestation (ISSUES K19).

The page on PyPI is [`docs/PYPI.md`](PYPI.md), not the README. PyPI shows it as it was at the upload, so a mistake on it
can only be corrected with a new version. It needs full `https://` links, and PyPI does not draw Mermaid diagrams.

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

1. Collect small corrections and release them together. One release a day is plenty.
2. On a branch, raise the version in `pyproject.toml` and `src/kp26kit/__init__.py`, in the README, `CITATION.cff`,
   `docs/OUTSIDE_RERUN.md` and `wiki/Rerun-it-yourself.md`. Add a CHANGELOG section and
   `.github/release-notes/vVERSION.md`. `tests/test_packaging.py` names every page that was forgotten.
3. Renew the freeze with `python tools/refreeze.py VERSION DATE`, copy the new Merkle root into `docs/OUTSIDE_RERUN.md`,
   and write the checksum list last (`python -m kp26kit sums .`).
4. Open a pull request. Every check must be green, and green again on `main` after the merge.
5. Ask the author for a yes to this version. Neither PyPI nor Zenodo takes a version back.
6. Run the workflow `release` with VERSION. It makes the tag and the GitHub release; Zenodo archives it.
7. Run the workflow `Publish kp26kit` on the tag `vVERSION` with `pypi`.
8. In an empty environment: `pip install kp26kit==VERSION`, then the commands on the page.
9. Run the workflow `wiki-sync`.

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
