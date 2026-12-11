# Contributing

Issues, questions and suggestions are welcome as GitHub issues. Because `kp26kit` is offered under both
AGPL-3.0 and a commercial licence, code can be accepted only if you agree in writing that the author may
release your contribution under both (see [`COMMERCIAL.md`](COMMERCIAL.md)).

Before a pull request: `python -m pytest -q`, then `python -m kp26kit sums .` to refresh `SHA256SUMS.txt`.
Changes to the frozen method text need a new version, a new freeze (`python tools/refreeze.py`) and a CHANGELOG entry.
