# The KP26 Method

*How KP26 Research Lab makes AI and computational research checkable by anyone*

**KEYUR SHAILESHKUMAR PATEL**, KP26 Research Lab (independent) · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
Method version 1.1.0 · written 2026-12-11, revised the same day after an outside technical review from the code of the nine public KP26 repositories · licence CC BY-NC-ND 4.0, or a commercial licence

## In one minute

The KP26 Method is a way of doing AI and computer-based research so that **anyone can check every claim, not just trust it**. It is used in all nine public KP26 Research Lab projects on [github.com/keyur140](https://github.com/keyur140).

It rests on six habits that work together:

1. **Write the plan down and freeze it first.** The questions, the tests and the pass/fail rules are fixed and registered publicly (on OSF) before the real data is looked at.
2. **One master seed for all randomness.** Every "random" choice comes from a single fixed number, so a rerun gives exactly the same result.
3. **Fingerprint everything.** Every file gets a SHA-256 fingerprint. If even one character changes later, the fingerprint no longer matches and anyone can see it.
4. **Numbers are never typed by hand.** Every result in a report is read by code from the run's own output files.
5. **Prove the machine works before trusting it.** Each pipeline must first find a known, planted answer, and must find nothing when nothing is there.
6. **Report everything, including what failed.** Null results, changes to the plan and known problems are published as openly as successes.

None of these habits is new on its own. What KP26 adds is doing **all of them, every time, in code**, so that the checks run automatically and cannot be skipped.

The habits are not tied to one field. The nine repositories cover science of science, AI evaluation, health AI, food-price forecasting, music generation and autonomous-racing software, and the same habits apply to any AI, software or data project. [`ANY_PROJECT.md`](ANY_PROJECT.md) shows how, in three levels.

## The problem it solves

Many published AI and computational results cannot be checked, even by people who want to. Four things usually go wrong:

| What goes wrong | Why it matters | The KP26 answer |
| --- | --- | --- |
| The plan changes after the data is seen | Researchers can, without meaning to, keep the analysis that looks best | Freeze and register the plan first |
| Results are typed into reports by hand | Typos, rounding, and quietly choosing the nicer number | Code writes every number |
| Code and data are not tied to the results | Nobody can prove which version produced a claim | SHA-256 fingerprints and manifests |
| Only positive findings get reported | The public record looks better than reality | Nulls, deviations and issues are published |

The biggest risk is not dishonesty. It is **self-deception**: a researcher who sincerely believes a result that came from a bug, a lucky seed or a moved goalpost. The method is built to catch that before anyone else has to.

## The life of a KP26 study

Every KP26 study moves through the same eight steps. The two highlighted steps are the heart of the method: once the plan is frozen and registered, nothing that shapes the result can change unnoticed.

```mermaid
flowchart LR
    A["1 · Plan<br/>questions, tests,<br/>pass/fail rules"] --> B["2 · Build and test<br/>code + known-answer<br/>checks"]
    B --> C["3 · Pilot<br/>EXPLORATORY,<br/>separate seed"]
    C --> D["4 · Freeze<br/>SHA-256 lock file"]
    D --> E["5 · Register<br/>OSF, DOI, timestamp"]
    E --> F["6 · Confirmatory run<br/>refuses if freeze broken"]
    F --> G["7 · Report<br/>code writes every number"]
    G --> H["8 · Publish<br/>nulls, deviations,<br/>Zenodo DOI"]
    style D fill:#257de0,color:#fff,stroke:#257de0
    style E fill:#257de0,color:#fff,stroke:#257de0
```

Steps 1 to 3 are where ideas are tried and the code is proven on data where the answer is known. Everything from step 4 onward is locked: the confirmatory run uses only what was registered, and any change becomes a written deviation.

## The practices in detail

### 1. Preregistration and the freeze

Before any confirmatory data is opened, the study plan is written down: hypotheses, measures, data periods, statistical tests, multiple-testing correction (usually Holm) and what counts as support. It is then registered on OSF, which gives it a permanent DOI and a public timestamp.

In code, the plan is **frozen**: a lock file (for example `prereg/LOCK.json` or `freeze/FREEZE.json`) stores the SHA-256 fingerprint of the plan, the settings and the code. Before a confirmatory run, the software compares every file with the lock.

- If everything matches, it reports `MATCHES_FREEZE` and runs.
- If anything changed, it reports `DEVIATION_FROM_FREEZE`, lists the files, and the confirmatory command refuses to start.

What cannot be known in advance (for example, test data still sealed) is described as a rule, not left open.

- **Added files count too.** A freeze lists the folders it covers, not only the files inside them. A script or config file added after the freeze is reported as `ADDED`, just like a changed file (`kp26kit`: `freeze(..., watch=["src/*", "config/*"])`).
- **A lock file cannot vouch for itself.** Whoever can change a file can also rewrite the lock and the checksum list so they agree again. The check is only trustworthy because the lock's fingerprint is *also* recorded somewhere the author cannot change later: the OSF registration, the Zenodo archive, and from v1.1.0 a signed build attestation (Sigstore) on each release. Checking a study means comparing the lock with that outside record, not only with itself.

### 2. Seeds: one master seed, and two kinds of data

Computers make "random" choices from a starting number called a **seed**. Same seed, same choices, every time. KP26 uses this deliberately.

- **One master seed per study.** It is usually the date the design was frozen, such as `20261025` or `20261108`. It is written in the config and in the preregistration, and it never changes after registration.
- **Every other seed is derived from it.** Code turns the master seed into independent sub-seeds, either with SHA-256 (`config.sub_seed`) or with NumPy `SeedSequence([seed, experiment, group, learner])`. Runs save their seeds (for example `inputs/seeds.json`), so any single learner, item or sample can be rebuilt on its own.
- **The two-seed rule: development data and registered data never share a seed.** Pilot runs, synthetic checks and practice items use a *separate* seed. In Logic × AI, the registered items come from `20261026` and the development items from `7110526`. A self-check then confirms that no development item equals a registered item.
- **Offsets with a written rule.** When a study needs extra streams, they are fixed offsets of the master seed and written down. In AI-to-learner: ECG age, the placebo cues use master seed + 7 (`20261033`), and the five teacher models use master seed + 1000 × k.
- **Several seeds when results could hinge on luck.** fsai-open tests every driving event on several seeded tracks (seeds 0 to 5), and Orchestra generates every request with three fixed seeds (11, 22 and 33), so one lucky track or sample cannot carry a claim.

**What a seed does and does not guarantee.** Seed *derivation* is fully deterministic: the same master seed and stream name always give the same sub-seed. End-to-end *execution* is a stronger property. The same seed can still give different numbers on a different random-number generator, library version, CPU or GPU, thread count, or AI model build. That is why studies also pin package versions, model revisions or file digests, use Docker where possible, set AI models to temperature 0 with a fixed seed, and report results over several seeds where luck could matter. A rerun on another machine is evidence to collect, not something a seed alone promises.

### 3. Fingerprints, manifests and Merkle roots

Every file in a study package, and every file a run produces, gets a **SHA-256 fingerprint**. Fingerprints are stored in a checksum file (`SHA256SUMS`, `MANIFEST_SHA256.txt` or `PACKAGE_MANIFEST.sha256`). Anyone can check them with one command, such as `sha256sum -c SHA256SUMS.txt` or the project's own `verify`.

- **Run manifests.** Each run writes `manifest.json` with the config fingerprint, the seeds, software versions and the hardware it ran on.
- **Merkle roots.** fsai-open and EARLY-ACT also combine all fingerprints into one **Merkle root**: a single code that changes if any file changes, easy to quote in a paper or release. From v1.1.0, `kp26kit` uses a path-bound rule (`kp26-v2`): each leaf hashes the file's path together with its fingerprint, and leaves and inner nodes are kept apart as in RFC 6962 (Certificate Transparency), so renaming, adding or reordering a file also changes the root. The v1.0.0 rule hashed fingerprints only, and is kept only to check v1.0.0 records.
- **Byte-identical reruns.** Where possible, a rerun must give the same bytes. fsai-open's `verify.py` reruns every safety scenario and driving event and checks their trace fingerprints match.
- **The fingerprint goes public.** The package's fingerprint is written on OSF, and each GitHub release is archived on Zenodo with its own DOI.

### 4. Code writes every number

No result is typed by hand. Reports, tables, figures and even plain-language summary sentences are generated from the run's own output files.

- Each repo has a script that builds its report or figures from `runs/` or `results/`.
- `REPRODUCE.md` is generated too, and CI fails if it is out of date (`--check`).
- In EARLY-ACT, a small local AI model may turn computed numbers into sentences, but a **number checker** rejects any sentence that contains a number the code did not compute.
- **A number checker is a screen, not a proof.** It confirms that each number equals *some* computed value. It cannot tell if a correct value from the wrong metric was used. The stronger form, in `kp26kit` from v1.1.0, writes reports as templates where every number is a named placeholder (`{{accuracy:.1%}}`). Code fills them from named outputs and keeps a trace of which output produced each number. A later check confirms that no traced number was edited by hand, that none is stale, and that no number in the text lacks a source.

### 5. Known-answer checks before real results

A pipeline must prove it works before its results count:

- **Known-answer gates.** In the Wake-up Engine, every AI model must rank real "sleeping beauty" papers above decoys before its scores are used (4 of 4 models passed, AUC 0.66 to 0.87). The Meaning Translator's Meaning Gate requires a model to pass at least 36 of 40 known-answer games.
- **Synthetic validation.** Data is simulated with a planted effect, and the pipeline must find it. It must also find nothing when there is no effect, and give null results on placebos and pre-trends (for example `make validate` in the Monoculture Alarm).
- **Placebos and blinding.** Studies include a condition that should not work (scrambled cues) and runs where labels are hidden, to show that an effect is not an artefact.

### 6. Self-checks, audits and honest records

- **Self-checks in every run.** Numbered checks (for example C1 to C17 in the ECG study) test that sealed data stayed sealed, that splits do not overlap and that outputs are complete. Pre-freeze audits run every rule in the plan (96 checks in the Discovery Horizon).
- **Sealed test data.** Confirmatory data, such as PTB-XL fold 10 in the ECG study or the locked items in the Discovery Horizon, is not opened until registration.
- **Exploratory is labelled exploratory.** Pilot outputs carry an EXPLORATORY label and are never combined with confirmatory results.
- **Three logs, always public.** `DECISIONS.md` records each design choice and why. `DEVIATIONS.md` records every change from the registered plan. `ISSUES.md` records known problems. Unsupported hypotheses are reported in the same place and size as supported ones.

### 7. Newer practices, from the projects in development

Three KP26 projects are still in development and their repositories are not public yet: **MEWS**, an open
migration early-warning and scenario system; **Vidya Open**, a free offline learning app; and the **Regional
Opportunity Finder**, which ranks the products and industries a country or Indian state could grow next. They
follow habits 1 to 6 and add practices that are now part of the method:

- **Future-data guard (MEWS).** At the start of every run, every value after a cut-off month is multiplied by
  50, and the run stops if any feature at or before that month changes. A leak would make any method look brilliant.
- **Name-blinding guard (MEWS).** A prompt to an AI model may not contain any country name, country code,
  route name, year or month name, so the model reasons from the facts it is given instead of "remembering" history.
- **Pinned, deterministic local AI (MEWS).** Models run locally through Ollama with temperature 0, top_k 1 and a
  fixed seed; each model file is identified by its SHA-256 digest, pinned for the confirmatory run; every
  prompt and answer is saved with its hash; nothing is sent to a cloud service.
- **Triple verification (MEWS).** Every run checks its own answers three ways: every number, date and name in
  every generated sentence is traced to a computed fact; key results are recomputed by a different route
  (for example a second optimiser); and parts of the run are executed again from scratch and must match.
- **Signed, learner-controlled offline updates (Vidya Open).** The app works with no network. Each release
  lists every file with its SHA-256 and one digest over the list, which can be signed (ECDSA P-256). Nothing
  updates by itself: a new version is downloaded next to the old one, every file is checked, and the app
  switches only if all checks pass; otherwise the old version stays.
- **Rebuild to the same bytes (Vidya Open).** `verify.py` checks every file hash and the Merkle root, then
  rebuilds the maths pack from source and requires the identical SHA-256.
- **Data stays on the device (Vidya Open).** Learner profiles and progress are encrypted on the device
  (AES-GCM, key from PBKDF2 with 200,000 rounds) and never sent anywhere.

- **A safety policy in code, with nothing secretly hidden (Regional Opportunity Finder).** A fingerprinted
  policy file (`safety/safety_policy.yaml`) sorts outputs into three levels: never recommended, shown at its
  true rank with a warning, or shown normally. Anything held back is written to a log with the rank it would
  have had. Warnings are added by code, not by the AI, so the AI cannot drop them. The scientific tests always
  use every item; the policy only changes what is shown.
- **An open benchmark that anyone can join (Regional Opportunity Finder).** A rolling history test over fixed
  test years, fixed scoring, six methods to beat and a leaderboard, with names hidden from the AI during the test.

`kp26kit` includes general versions of the future-data guard, the name-blinding check, the number checker's
rules and the offline release check (see [`ANY_PROJECT.md`](ANY_PROJECT.md)).

## How the code is written

The method lives in the code, not in good intentions. Every KP26 repository follows the same engineering pattern.

**One command per job.** Each project exposes a small set of commands that anyone can run, for example:

| Command (pattern) | What it does |
| --- | --- |
| `check` / `selftest` | Runs in about a minute with no downloads and proves the install works |
| `quick` / `pilot` | A small exploratory run, always labelled EXPLORATORY |
| `freeze` | Fingerprints the plan, settings and code into the lock file |
| `status` | Says `MATCHES_FREEZE` or lists what changed |
| `run` / `confirm` | The registered run; refuses to start if the freeze is broken |
| `verify` | Re-checks every fingerprint, and reruns scenarios where possible |
| `package` | Builds a byte-reproducible zip whose fingerprint goes on OSF |

**Everything that matters is in config.** Every number that shapes a study (seeds, thresholds, model names and revisions, data periods) lives in one config file with a comment saying where it came from. Code reads it; nobody hard-codes a study choice.

**Guards stop known mistakes.** Code refuses to run when a rule would be broken: future data leaking into a forecast, a sealed fold being opened, development and registered items overlapping, a confirmatory run on a changed freeze, or a number in a report that code did not compute.

**Pinned and repeatable.** Package versions are pinned (for example `requirements.lock`), model revisions are pinned by commit, and five of the nine repos ship a Dockerfile that rebuilds the same environment. Studies prefer free, open-weight models and CPU-only runs where possible, so anyone can repeat them at little or no cost.

**Tested on every change.** Every repo has an automated test suite. In eight of the nine it runs on GitHub Actions for every push and pull request; EARLY-ACT runs its tests inside its twice-monthly live workflow. Tests include known-answer bytes, determinism (same seed, same output) and "test the tests" checks that a broken pipeline really does fail. Each repo also runs the OpenSSF Scorecard security check and is archived on Zenodo at every release.

**Provenance in every file.** Source files start with a header naming the author, ORCID and affiliation. Each run folder carries its manifest, seeds, logs and checksums, so a single folder is enough to check a result.

**AI assistance, stated openly.** Code and documents are drafted with an AI assistant (Claude, by Anthropic). The research questions, hypotheses and every design decision are the author's, and every number comes from ordinary code and tests that anyone can rerun.

## Where the method is used

All nine public KP26 repositories apply the method. The table shows where each practice lives in each repo.

| Project | Registered plan (OSF) | Master seed | Freeze or lock | Fingerprints | Proof it works first |
| --- | --- | --- | --- | --- | --- |
| [Wake-up Engine](https://github.com/keyur140/wakeup-engine) | [H948R](https://doi.org/10.17605/OSF.IO/H948R) | 20261026 | frozen sample and config | `MANIFEST_SHA256.txt` | Known-answer gate, 4 of 4 models passed |
| [Logic × AI](https://github.com/keyur140/logic-x-ai) | [6H89J](https://doi.org/10.17605/OSF.IO/6H89J) | 20261026 (dev items: 7110526) | `freeze/FREEZE.json` | `SHA256SUMS.txt` | Synthetic exploratory runs on a separate seed |
| [Monoculture Alarm](https://github.com/keyur140/monoculture-alarm) | [WVUC7](https://doi.org/10.17605/OSF.IO/WVUC7) | 20261025 | `prereg/FREEZE.json` | `SHA256SUMS.txt`, checked in CI | Planted-effect validation, placebo, pre-trend |
| [Discovery Horizon](https://github.com/keyur140/discovery-horizon) | [AEVJ8](https://doi.org/10.17605/OSF.IO/AEVJ8) | 20261026 | `prereg/lock.json` | `PACKAGE_MANIFEST.sha256` | 96-check pre-freeze audit, sealed locked items |
| [Meaning Translator](https://github.com/keyur140/meaning-translator) | [839BN](https://doi.org/10.17605/OSF.IO/839BN) | 20261025 | `osf/FREEZE.json` | `SHA256SUMS` | Meaning Gate, at least 36 of 40 games |
| [AI-to-learner: ECG age](https://github.com/keyur140/ai-to-learner-ecg-age) | [S8RDX](https://doi.org/10.17605/OSF.IO/S8RDX) | 20261026 (placebo: +7) | `prereg/LOCK.json` | `PACKAGE_SHA256SUMS.txt` | Synthetic validation, placebo cues, blinded runs, checks C1 to C17 |
| [EARLY-ACT KP26](https://github.com/keyur140/early-act-kp26) | [8EYXK](https://doi.org/10.17605/OSF.IO/8EYXK), results [Q3MY5](https://doi.org/10.17605/OSF.IO/Q3MY5) | 20261108 | registered data snapshot | per-run SHA-256 and Merkle root | Leakage guards, number checker, practice years before hidden years |
| [KeyurTattva Orchestra](https://github.com/keyur140/keyurtattva-orchestra) | [AMBGF](https://doi.org/10.17605/OSF.IO/AMBGF) | generation seeds 11, 22, 33; bootstrap 20261027 | config and requests fingerprinted in the report | `SHA256SUMS` per run and for the package | Two pre-study technical checks, kept even when one crashed |
| [fsai-open](https://github.com/keyur140/FS-AI-OPEN) | engineering project, not a study | seeded tracks 0 to 5 | release fingerprint | `SHA256SUMS.txt` and Merkle root | 194 checks, byte-identical reruns |

One real example shows the habits working together. On 27 November 2026, after the Wake-up Engine was frozen but before it was registered, a faulty test started the confirmatory command twice. Both starts were stopped while still on item 1 of 79, and no result was computed. Nothing was hidden: the issue is logged as I21 in `ISSUES.md`, decision D20 and deviation A1 excluded the touched item and re-froze the study, the test was fixed to check the freeze first, and both partial runs are kept unchanged in `runs/_INCIDENT_2026-11-27_accidental_confirm/` as evidence.

## How the method relates to existing work

The KP26 Method does not invent its building blocks. Preregistration, SHA-256 fingerprints, Merkle trees, seeded randomness, generated reports and known-answer tests are all established. What it adds is a particular **integration**: the six habits enforced together *in code* (commands that refuse to run, checks that fail CI), a small reusable toolkit, and use across nine real projects in very different fields. It is meant to work alongside the frameworks below, not to replace them.

| Framework | What it covers | How the KP26 Method relates |
|---|---|---|
| **TOP 2025** (Transparency and Openness Promotion Guidelines, Center for Open Science) | Research practices such as registration, protocols, analysis plans and data and code transparency, plus verification practices and verification studies, at levels from disclosure to independent certification | KP26 studies meet many of these practices, and enforce several of them in software (lock files, refusing confirmatory commands). TOP's independent certification and verification studies are exactly what KP26 still lacks |
| **FAIR4RS** (FAIR principles for research software, Barker et al., *Scientific Data*, 2022) | Findable, accessible, interoperable and reusable research software | KP26 repositories use DOIs, licences and citation files, but focus more on controls inside a study run (freeze, seeds, number tracing) than on software metadata |
| **Workflow Run RO-Crate** (Leo et al., *PLOS ONE*, 2024) | A standard, W3C PROV-aligned package of a workflow run's inputs, outputs, code and provenance | KP26 run manifests record similar facts in their own format. Exporting them as RO-Crate would make them interoperable; this is not done yet |
| **SLSA provenance and in-toto** | Signed, verifiable records of how a software artefact was built | KP26 applies integrity controls to research plans, inputs and reported numbers. From v1.1.0 its releases also carry a signed build attestation, borrowing this idea |
| **Reproducibility tenets for computational workflows** (Pritchard and Wicenec, *Future Generation Computer Systems*, 2025) | Formal reproducibility tenets for workflows, with cryptographic workflow signatures in the DALiuGE system | Close prior art for hash-based run signatures. KP26 should be compared with it rather than present such signatures as new |

**Positioning in one line:** an integrated, code-enforced framework that brings research-integrity and software-engineering controls into one reusable workflow, not the first reproducibility framework.

**How it should be evaluated.** The fair test is a comparison with these frameworks under a protocol fixed in advance. Which kinds of failure does each detect (changed input, added file, edited number, leaked future data)? How much manual work is left? Does a result reproduce on a second machine? Can an outside researcher rebuild it with no help from the author? None of this has been done yet.

## Honest limits

The method makes claims **checkable**. It does not make them **true**.

- **A clean process can still answer the wrong question.** Freezing a weak design only freezes the weakness.
- **Automatic measures are proxies.** Many KP26 studies use automatic scores and AI judges rather than human raters; those carry their own biases.
- **Fingerprints prove sameness, not correctness.** A hash shows a file did not change. It cannot show the file was right in the first place.
- **Environments drift.** Different hardware or package versions can change a few low-level results. Pinning and Docker reduce this; they do not remove it.
- **It costs time.** Freezes, self-checks and logs add engineering work to every study.
- **A checksum list cannot authenticate itself.** Changing a file and its manifest together goes unnoticed unless the fingerprint is also held outside the author's control (registration, archive, signed attestation).
- **Number checking binds values, not meaning,** unless reports are rendered from named outputs with a trace.
- **Seeds fix the random choices, not the whole computer.** Exact reruns also need the same software, hardware and model builds.
- **No interoperable provenance format yet.** Run manifests are KP26's own JSON, not RO-Crate or W3C PROV.
- **Independent replication is still missing.** No one outside the lab has yet rerun a KP26 study end to end. External review and prospective tests remain essential. **This is the most important next milestone**, ahead of any new feature.

## Suggestions and next steps

This repository is the first of these steps: the method now has its own home, a written seed standard ([`SEED_STANDARD.md`](SEED_STANDARD.md)), a compliance checklist ([`CHECKLIST.md`](CHECKLIST.md)) and a reference toolkit (`kp26kit`). Its OSF registration text is in [`osf/OSF_REGISTRATION.md`](osf/OSF_REGISTRATION.md). The nine existing studies keep their own registered code; `kp26kit` is for new studies and is not used inside them.

What would make the method stronger:

1. **One shared toolkit instead of nine copies.** Today each repo has its own freeze, hash and verify code (`provenance.py`, `integrity.py`, `freeze.py`). `kp26kit` in this repository (`sub_seed`, `freeze`, `status`, `verify`, `merkle_root`, `number_check`) is the shared version for new studies. *Status: done as a reference implementation; existing studies are not changed, because their code is frozen.*
2. **A study template.** A cookiecutter template with the folders, config, lock file, self-checks, three logs and CI already in place, so a new study starts compliant on day one.
3. **A written seed standard.** Make the rules in section 2 explicit: master seed = freeze date; sub-seeds by SHA-256 of (master seed, stream name); a separate development seed; offsets only by documented rule. *Status: written, see [`SEED_STANDARD.md`](SEED_STANDARD.md).*
4. **One fingerprint format everywhere.** Today the files are named `SHA256SUMS`, `SHA256SUMS.txt`, `MANIFEST_SHA256.txt`, `PACKAGE_MANIFEST.sha256` and `PACKAGE_SHA256SUMS.txt`. One name and one rule (every tracked file except the list itself) would make checking easier.
5. **A KP26 compliance checklist.** A one-page checklist, and a CI job that checks it, so each repo can show a "KP26 Method" badge that is earned, not claimed. *Status: checklist written, see [`CHECKLIST.md`](CHECKLIST.md); the CI job and badge are still to do.*
6. **Outside replication (top priority).** Invite one external researcher to rerun one study from its OSF package on a clean machine, without the author's help, and publish what they find, whatever it is.
7. **Timestamped signatures.** Sign release fingerprints (for example with Sigstore) so the date and the author of each freeze are provable without trusting GitHub alone. *Status: from v1.1.0 the release workflow adds a signed build attestation (Sigstore, via GitHub) for the package, the lock file and the checksum list.*
8. **Interoperable provenance.** Export run manifests as Workflow Run RO-Crate / W3C PROV.
9. **A comparative evaluation.** Test the method against TOP 2025, FAIR4RS, RO-Crate and workflow systems under a preregistered protocol, measuring which failures each one detects.

## Glossary

| Word | Plain meaning |
| --- | --- |
| Confirmatory | The real test of a hypothesis, run once, exactly as registered |
| Exploratory | Trying things out; useful, but never counted as evidence |
| Preregistration | Publishing the plan before seeing the real data |
| OSF | Open Science Framework, a free public site that timestamps and stores study plans and gives them a DOI |
| DOI | A permanent link that always points to the same record |
| Zenodo | A CERN-run archive that stores each software release and gives it a DOI |
| Freeze / lock file | A saved list of fingerprints of the plan and code at registration time |
| Seed | The starting number for a computer's "random" choices; same seed, same choices |
| Master seed | The one seed a whole study's randomness comes from |
| SHA-256 fingerprint | A 64-character code computed from a file; change one letter and it changes completely |
| Merkle root | One fingerprint that combines all the file fingerprints |
| Known-answer check | A test where the right answer is known in advance, to prove the machine works |
| Placebo | A condition that should not work, to show an effect is real |
| Null result | A test that found no effect; still reported |
| Holm correction | A rule that makes it harder to call a result significant when many tests are run |
| CI | Automatic checks that run on every change to the code |
| Deviation | Any change from the registered plan; always written down |

---

*Copyright (C) 2026 KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent). This document is licensed under CC BY-NC-ND 4.0 ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)); commercial or adapted use needs a written licence ([`COMMERCIAL.md`](COMMERCIAL.md)). Conducted independently; not an official Brunel University London project. Drafted with help from an AI assistant (Claude, by Anthropic) under the author's direction; every fact in it was checked against the public repositories.*
