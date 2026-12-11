# Changelog

## 1.1.0 (2026-12-11)

Fixes from an outside technical review of v1.0.0.

- **Freeze catches added files:** `freeze(..., watch=[...])` / `--watch`; `status` reports `ADDED` for any new file under a watched folder (tracked or not, caches ignored). Lock files are now version 2; version 1 locks still verify.
- **Path-bound Merkle roots (rule `kp26-v2`):** leaves hash path + fingerprint, with RFC 6962 domain separation and tree layout (no duplicated nodes). `merkle_root` (rule `kp26-v1`) is kept only to check v1.0.0 records.
- **Outside trust anchor:** the release workflow adds a signed build attestation (Sigstore via GitHub) for the package, the lock file and SHA256SUMS.txt. METHOD.md now says plainly that a manifest cannot authenticate itself.
- **Numbers bound to named outputs:** `render` / `check_report` (CLI `render`, `check-report`) fill `{{fact:spec}}` placeholders and keep a trace; edited, stale and untraced numbers are reported. `number_check` is documented as a screen.
- **Seed wording:** SEED_STANDARD.md and METHOD.md separate deterministic seed derivation from end-to-end deterministic execution.
- **Related work:** METHOD.md compares the method with TOP 2025, FAIR4RS, Workflow Run RO-Crate, SLSA/in-toto and Pritchard and Wicenec (2025), states its positioning, and makes outside replication the top priority.
- The repository's own freeze now also watches `src/`.

Version 1.0.0 stays as registered on OSF (osf.io/xte3m) and archived on Zenodo (10.5281/zenodo.25094075).

## 1.0.0 (2026-12-11)

- First public version of the KP26 Method as its own repository.
- METHOD.md: the method as practised in the nine public KP26 repositories, checked against their code.
- ANY_PROJECT.md: how to apply it to research, AI and ML, software, data pipelines and simulations, in three levels.
- SEED_STANDARD.md (rules S1 to S6) and CHECKLIST.md (20 items).
- METHOD.md section 7: newer practices from MEWS, Vidya Open and the Regional Opportunity Finder (in development).
- kp26kit 1.0.0: seeds, future-data and name-blinding guards, SHA-256 checksum files, Merkle roots, freeze and status, number checker (rounding, percentage, significant-figure and direction rules), release manifests and update checks for offline web apps (the Vidya Open digest rule), Subresource Integrity and precache manifests, command line, tests.
- Wiki pages in wiki/ (synced by the wiki-sync workflow) and a release workflow that checks everything before publishing.
- The method text is frozen in freeze/FREEZE.json; every tracked file is listed in SHA256SUMS.txt.

Any change to the frozen method text needs a new version number, a new freeze and an entry here.
