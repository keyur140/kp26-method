# Changelog

## 1.2.6 (2026-12-26): a page of its own on PyPI, and checks before an upload

The toolkit's code does what it did in 1.2.4; only its version number changed. No method text and no seed changes.

- **Page on PyPI (K18):** 1.2.4 and 1.2.5 showed the README of this repository there. 23 of its links and three pictures
  did not work, four diagrams were shown as code, and it named GitHub Packages, where the package never was. The package
  now has its own page, [`docs/PYPI.md`](docs/PYPI.md). A test checks its links and runs its commands.
- **Upload:** the built package is installed and passes all tests on Python 3.10 to 3.14 before it can be uploaded. An
  upload is started by hand, on the tag that the workflow `release` made. A tag alone uploads nothing.
- **Same version everywhere (K19):** a test compares the version on the front page, in `CITATION.cff`, on the rerun page,
  in the lock file, in this file and in the release notes. 1.2.4 and 1.2.5 went out with 1.2.3 on some of them.
- **GitHub Packages:** the upload step is gone from `publish.yml`. GitHub Packages has no registry for Python packages, so
  the step failed for 1.2.4 and 1.2.5.
- **README:** the paragraph about the versions, which 1.2.4 had shortened to one line, is back and up to date. The logo
  banner added on 26 December is taken out. `pip install kp26kit` replaces the longer command here, in the Wizard's guide
  and in the wiki.
- The tests also run on Python 3.11 and 3.14. The one-time workflow `patch-1.2.5.yml` is removed.

## 1.2.5 (2026-12-26): wording only

The same toolkit code as 1.2.4, apart from its version number. The package description says that kp26kit is on PyPI,
and the rerun instructions name the current release.

## 1.2.4 (2026-12-26): fixes after an outside audit, and the first release on PyPI

These fixes answer a read-only audit of 2026-12-19, which another AI tool made at the author's request. Each finding
was reproduced before it was fixed. This is the first kp26kit release on PyPI; see `docs/PUBLISHING.md`. The released
v1.2.3 and its Zenodo archive are unchanged. The method documents are unchanged and no seed changes.

**Fixed**
- **K12:** a number without its leading zero (`.5`) is now checked like any other number.
- **K13:** a fact must be a number, or text with no digit in it; only plain number formats are accepted.
- **S17:** the scan for keys now reads every file of a package, whatever its size.
- **S18:** the package folder, made from `slug` and `version`, must be one plain name.
- **W16:** `wizard hook --install` refuses when git reads hooks from another folder, and `status` warns.
- **K14:** `freeze` and `write_sums` write only inside the project; a freeze needs a label, a real date and a
  whole-number seed. **K15:** spaces in checksum files and special characters in offline-app URLs.
- On Windows, file names that Windows reads as something else (`CON`, `a.txt:x`, `a.txt.`) are refused, and file
  patterns are case-sensitive as on Linux.
- `python -m kp26kit --help` now lists every command, the Wizard included.

**What may now be refused:** text facts with digits, fill characters in formats, a package name with spaces, a freeze
date not written YYYY-MM-DD, and a lock or checksum file outside the project.

**Documents:** `ISSUES.md` K12 to K17, M8, W16, S17, S18; `SECURITY.md` rules 6, 10, 16, 17 and 19; `LICENSE-DOCS.md` now names
the same documents as `NOTICE.md`; `CITATION.cff` has the right release date and the v1.2.3 DOI.
The README and the wiki now show MEWS, Vidya Open and the Regional Opportunity Finder as public projects (12 in all).

**Tests:** 83 new in `tests/test_audit_fixes.py` (407 in total).

## 1.2.3 (2026-12-17): one Merkle rule everywhere, two corrected commands, and where the habits come from

Small fixes found by reading, plus two documents. No breaking change to any command.

**Fixed**
- **K10:** `precache_manifest` (the `{url, revision}` file list of an offline app) computed its Merkle root with
  the older digest-only rule `kp26-v1`. It now uses the path-bound rule `kp26-v2`, the same as a freeze, and
  records `"merkle_rule": "kp26-v2"`. The entries do not change; the root of a rebuilt list does. The Hello
  World app was rebuilt, so its service worker and release list have new fingerprints.
- **K11:** ANY_PROJECT.md and the wiki showed `release app/version.json ... --root app` and
  `precache dist/precache.json ... --root dist`. The output name is read inside `--root`, so the examples wrote
  to the wrong folder or failed. They now show `version.json` and `precache.json`. A test runs both commands.
- **ISSUES.md:** the ids W7 to W10 were used twice in 1.2.2. The 1.2.2 rows are now W12 to W15.

**Method text**
- ANY_PROJECT.md changed in two command lines (K11), so the freeze is renewed for 1.2.3. METHOD.md,
  SEED_STANDARD.md and CHECKLIST.md are byte-identical to 1.1.0.

**Documents**
- `docs/GANATRI.md`: where the six habits come from. The everyday Gujarati habit of *ganatri* (reckoning before
  acting), the author's account quoted from two books, the published history of Gujarat's ledgers, the hundi and
  shared village accounts, and older Indian practices of counting and checking, with 19 references. It states
  that a tradition is not evidence that a method works. A test checks every quotation against the books.
- `docs/OUTSIDE_RERUN.md`: one page for a person outside the lab to rerun the smallest study and report the
  result, passed or failed (ISSUES.md M1).
- `ISSUES.md`: K10, K11, M7.

**Tests:** 5 new (324 in total): two in `tests/test_kp26kit.py` and three in `tests/test_v123.py`.

## 1.2.2 (2026-12-14): Hello World with evidence, and the pieces that were still missing

Six things asked for earlier and not yet built, plus an evaluation that attacks the method's own example. The four
method documents are byte-identical to 1.1.0; the freeze is renewed because `src/` changed. No breaking change.

**Hello, KP26 World** (`examples/hello-kp26-world/`)
- The smallest complete KP26 project: one command runs all six habits on a seeded coin flip and checks that the
  results are byte-identical to the published ones (same output on Python 3.10 to 3.13).
- **An offline app (PWA)** built from the result by `build_app.py`: one page, no library, no outside address. The
  service worker checks the SHA-256 of every file before it installs, never updates by itself, and the page can
  recheck all nine files in the browser. Checked by hand in Chromium, online and offline (see ISSUES.md K8).
- **Break it** (`break_it.py`): 34 controlled attacks and one control on throw-away copies, with what each check
  said. 28 detected, 6 missed by the check that was asked; each miss says what closes it. The table is in
  `evaluation/EVALUATION.md` and a test checks that it reproduces.
- `AUTHOR.md`: a short biography of the author, each fact tied to a public record; the same text is in the app.

**Wizard**
- `wizard wisdom`: one saying a day from the author's books, word for word, chosen by a seed (109 sayings).
- `wizard advise --board`: the advisory rules sorted into six seats, with a devil's advocate that only asks.
- `wizard runs`: reads the build log, which is now chained (each line carries the fingerprint of the one before)
  and records the system-prompt fingerprint, kit version and settings. It flags a model, prompt or setting that
  changed between rounds and a saved prompt or answer that no longer matches its fingerprint.
- `wizard check` and `wizard hook install|remove|status`: an optional pre-commit check that stops a commit when
  the advisory rules fail. It refuses to overwrite a hook it did not write.
- **Fixed (S16):** AI-written code could call the freeze through a renamed import (`k.freeze(...)`). Found by the
  evaluation above. Any attribute call to `freeze`, `write_sums` or `refreeze` is now blocked.

**Documents**
- `CHARTER.md`: the eight principles of The Universal Ethical Charter for AI, quoted from the book, each with
  what kp26kit does about it and what it cannot do. A test checks every quote against the book.
- `docs/SOTA_REPORT_2026-12-14.md`: a dated report by Claude (Anthropic) that sets the method beside the published
  state of the art, with 62 references, the evidence, and the gaps in order of importance.
- `SECURITY.md`: rules 18 to 20 and three new known limits. `ISSUES.md`: K5 to K9, W7 to W11, S16.

**Tests:** 47 new (319 in total): `tests/test_hello.py` (9) and `tests/test_v122.py` (38).

## 1.2.1 (2026-12-14): security and integrity hardening

No new features. This release answers an adversarial source-code review of 1.2.0 (commit `42d5618`), finding by
finding. The four method documents are byte-identical to 1.1.0; the freeze is renewed because `src/` changed.
The security model, the rules and their tests are in `SECURITY.md`; `ISSUES.md` lists every finding as S1 to S15.

**Credentials and privacy (Wizard)**
- A project's `wizard_config.json` may now set only `provider`, `model`, `effort`, `fallbacks`, `max_tokens`,
  `timeout`, `local_model`, `local_seed`, and `"redact": true`. The address a key is sent to (`api_url`), the
  variable it is read from (`api_key_env`), a key in the file, the "local" model's address (`local_url`) and
  switching redaction off are read **only** from the user's own file, `~/.kp26kit/wizard_config.json`. Refused
  lines are printed. **Breaking:** a key or address in a project file is now ignored.
- Settings are validated (https only, number ranges, known values). Requests never follow redirects.
- An "ollama" address that is not localhost counts as a cloud call: warning, redaction, question.
- Before each cloud call the Wizard shows the destination, flags a non-official address, and previews the redacted
  text. With no way to ask (library use with no `confirm`), nothing is sent. **Breaking** for library callers.
- Upload tokens are sent only to the service's own address; a Zenodo or OSF answer pointing elsewhere is refused.

**Paths, manifests, locks (core)**
- New module `kp26kit.paths` (`safe_name`, `safe_path`, `UnsafePath`), used by `freeze`, `hashing`, `web` and the
  Wizard: no `..`, absolute paths, backslashes, control characters, or links that lead out of the project.
- `check_release` refuses malformed and empty manifests, bad digests and unsafe names; `release_manifest` needs a file.
- `status` fails closed: unknown lock version or Merkle rule, no files, bad digests or unreadable JSON give
  `DEVIATION_FROM_FREEZE` with `LOCK INVALID`. An unknown rule is no longer read as `kp26-v1`.
- `read_sums` raises `BadSums` on damaged lines, unsafe paths and duplicates; `verify_sums` reports
  `BAD CHECKSUM FILE`. Merkle functions accept only 64-character lower-case digests. `sri` streams large files.
- The command line prints `REFUSED: ...` or `ERROR: ...` and exits 2 instead of a traceback.

**Packaging**
- Packages hold real files only: symbolic links (in, out, broken) stop `wizard publish` and `tools/package.py`.
- Secret files are left out at any depth (`.env*`, keys, credential files, `wizard_config.json`), and the finished
  zip is scanned for keys and tokens.

**AI-written code**
- `rule_audit` also reads the syntax tree: renamed imports, `from os import system`, computed `getattr`,
  `importlib`, `ctypes`, `pickle`, `builtins`, dunder tricks. Code that does not parse is refused.
- Tests of AI-written code run in a cleaned environment (no keys or tokens inherited), with no terminal input
  and, on Linux and macOS, a CPU limit. This is damage reduction, not a sandbox.

**Checks**
- `future_leak_check` reports past features that appear or vanish when the future changes, and passes copies to `build`.
- `sub_seed` refuses stream names that contain `:` or are empty, and types other than text and whole numbers, so
  `("a:b",)` and `("a", "b")` can no longer collide. The formula is unchanged: every existing seed stays the same.
  **Breaking** only for a stream name with a colon in it.
- `number_check` reads scientific notation (`1e3`, `1.2e-3`) as one number.
- `check_report` validates the trace (types, spans inside the text, no overlaps).

**Tests and CI:** 107 new adversarial tests in `tests/test_security.py` (272 in total). CI also builds the package
twice and compares the bytes, and tests Python 3.12.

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
