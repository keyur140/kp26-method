# Changelog

## 1.2.0 (2026-12-14)

The KP26 Wizard and the Otla module. The four method documents (METHOD.md, ANY_PROJECT.md, SEED_STANDARD.md,
CHECKLIST.md) are byte-identical to 1.1.0; the freeze is renewed because the toolkit under `src/` grew.

- **`python -m kp26kit wizard`**, an optional layer that uses only the standard library (kp26kit still has no dependencies):
  `init` (project layout, plan, working code, fixed proof-first tests, logs, citation, environment capture), `advise`
  (read-only health check with next steps), `ask` (local knowledge base, BM25 keyword search), `build` (an AI model
  drafts code; tests run; failures go back for up to three fixes), `audit`, `lock`, `otla`, `publish`, `config`.
- **The AI cannot touch the truth engine.** AI output is saved only through a write guard (under `src/`, `tests/`,
  `report/`, `notebooks/`); fixed rules refuse code that writes lock or checksum files, runs shell commands or deletes
  files; tests are locked during fix rounds; the core modules never import the Wizard. Freezing and fingerprinting stay
  in the core.
- **No faked success.** With no model, no key, a rate limit or any failure, the Wizard prints
  `[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]` with the reason and continues in manual mode.
- **Data-leak screen.** A warning and a question before every cloud call; e-mail addresses, phone numbers, ID numbers,
  card numbers, IP addresses and keys are removed from cloud prompts. Local models (Ollama) run with temperature 0,
  top_k 1 and a fixed seed.
- **AI log.** Every round is recorded in `logs/WIZARD_LOG.jsonl` with the SHA-256 of the prompt, the answer and each saved file.
- **Guided publishing** for GitHub, OSF, Zenodo and ORCID: a read-only preflight, a byte-reproducible package with its
  SHA-256, filled-in OSF registration text and Zenodo metadata, and step-by-step connection guides. Uploads need a token
  in an environment variable and a typed confirmation, and create only private repositories and projects and draft deposits.
- **Otla module** (`wizard otla`, `docs/OTLA.md`): turns a problem noticed by an ordinary person into a small
  count-and-cost project, with the people affected asked first.
- **Knowledge base:** cards for the method, seeds, checklist, publishing, ethics, Otla and the Wizard, plus the full
  text of the author's three books (see NOTICE.md).
- New documents `docs/WIZARD.md` and `docs/OTLA.md` with illustrations (`docs/img/`), wiki pages for the Wizard and the Otla, and 136 new tests that never touch the network.

- **`ISSUES.md`:** the public list of known problems and limits (habit 6), for the method, the core, the Wizard and the Otla module.

Not done in this version: the publishing calls are tested against stand-ins, not the live services.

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
