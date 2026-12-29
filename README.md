<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:257DE0,50:6C5CE7,100:F47230&height=160&section=header&text=The%20KP26%20Method&fontColor=ffffff&fontSize=46&desc=Research%20and%20engineering%20that%20anyone%20can%20check%2C%20not%20just%20trust&descSize=15&descAlignY=72" alt="The KP26 Method" width="100%"/>
</p>

# The KP26 Method

**The shared blueprint of KP26 Research Lab: how every KP26 project makes its claims checkable by anyone, plus `kp26kit`, a small toolkit that does the checks in code.**

The KP26 Method is the author's own method: designed by KEYUR SHAILESHKUMAR PATEL and developed through the KP26 Research Lab projects in 2026. In one sentence: it is a modern computational framework that translates disciplined reckoning, discernment and accountability into reproducible, auditable and machine-verifiable research and engineering practices. Its parts are established practices; what it adds is putting them together in one method and one toolkit.

The latest release is 1.2.6 (26 December 2026). `kp26kit` is on [PyPI](https://pypi.org/project/kp26kit/): `pip install kp26kit`. Version 1.2.6 gives the package a page of its own there and more checks before an upload; the toolkit's code does what it did in 1.2.4. Versions 1.2.4 and 1.2.5 carry the fixes made after 1.2.3 and the first packages for PyPI, listed at the top of [`CHANGELOG.md`](CHANGELOG.md); the method text is unchanged. To repeat a published result, use the release that the result names. Version 1.0.0 is registered on OSF as a method ([osf.io/xte3m](https://osf.io/xte3m/), submitted 2026-12-11). Version 1.2.3 moves the offline-app file list to the path-bound Merkle rule, corrects two commands in ANY_PROJECT.md, and adds two documents: where the method's habits come from ([`docs/GANATRI.md`](docs/GANATRI.md)) and a one-page procedure for an outside rerun ([`docs/OUTSIDE_RERUN.md`](docs/OUTSIDE_RERUN.md)). Version 1.2.2 adds a starter example with an offline app and a break-it evaluation ([`examples/hello-kp26-world/`](examples/hello-kp26-world/)), the charter ([`CHARTER.md`](CHARTER.md)), and four Wizard commands: `wisdom`, `runs`, `check` and `hook`, plus `advise --board`. Version 1.2.1 is a security and integrity hardening release that answers an adversarial code review ([`SECURITY.md`](SECURITY.md)). Version 1.2.0 added the **KP26 Wizard**, an optional guide that sets up, checks, drafts and helps publish a project, and the Otla module for community problems ([`docs/WIZARD.md`](docs/WIZARD.md), [`docs/OTLA.md`](docs/OTLA.md)); the method text itself is unchanged from 1.1.0. Version 1.1.0 applied the fixes from an outside technical review: added-file detection in freezes, path-bound Merkle roots, signed release attestations, numbers traced to named outputs, precise seed wording, and a section on how the method relates to TOP 2025, FAIR4RS, RO-Crate and SLSA.

**KEYUR SHAILESHKUMAR PATEL**
ORCID: https://orcid.org/0009-0008-5261-043X
(1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK
(2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

![method](https://img.shields.io/badge/release-v1.2.6-257de0)
[![PyPI](https://img.shields.io/pypi/v/kp26kit?label=PyPI%20kp26kit&color=257de0)](https://pypi.org/project/kp26kit/)
[![Hugging Face Space](https://img.shields.io/badge/Hugging%20Face-Space-ffcc4d)](https://huggingface.co/spaces/kp26-research-lab/kp26-method)
[![OSF](https://img.shields.io/badge/OSF-xte3m-00b894)](https://osf.io/xte3m/)
[![DOI v1.0.0](https://img.shields.io/badge/DOI%20v1.0.0-10.5281%2Fzenodo.25094075-1682d4)](https://doi.org/10.5281/zenodo.25094075)
[![DOI v1.2.6](https://img.shields.io/badge/DOI%20v1.2.6-10.5281%2Fzenodo.25662229-1682d4)](https://doi.org/10.5281/zenodo.25662229)
![used in](https://img.shields.io/badge/used%20in-12%20public%20repos-6c5ce7)
![wizard](https://img.shields.io/badge/%F0%9F%A7%99%20wizard-init%20%C2%B7%20advise%20%C2%B7%20build%20%C2%B7%20publish-f47230)
![otla](https://img.shields.io/badge/%F0%9F%AA%91%20otla-community%20problems-00b894)
![checklist](https://img.shields.io/badge/checklist-20%20items-f47230)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![code](https://img.shields.io/badge/code-AGPL--3.0%20%2B%20commercial-lightgrey)
![docs](https://img.shields.io/badge/docs-CC%20BY--NC--ND%204.0%20%2B%20commercial-lightgrey)
[![tests](https://github.com/keyur140/kp26-method/actions/workflows/tests.yml/badge.svg)](https://github.com/keyur140/kp26-method/actions/workflows/tests.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/keyur140/kp26-method/badge)](https://scorecard.dev/viewer/?uri=github.com/keyur140/kp26-method)
[![Zenodo DOI](https://zenodo.org/badge/1492753373.svg)](https://zenodo.org/badge/latestdoi/1492753373)

---

## 📖 Read this first

| Document | For whom | What it gives you |
|---|---|---|
| 📘 [**METHOD.md**](METHOD.md) | Everyone, technical or not | The full method: six habits, the eight-step life of a study, how the code is written, where each practice lives in the nine repos, honest limits, glossary |
| 🌍 [**ANY_PROJECT.md**](ANY_PROJECT.md) | Anyone starting a project | How to use the method for research, AI and ML, software, data pipelines, simulations and edge-first offline apps (PWAs), in three levels |
| 🎲 [**SEED_STANDARD.md**](SEED_STANDARD.md) | Developers | The six seed rules (master seed, derived sub-seeds, the two-seed rule) |
| ✅ [**CHECKLIST.md**](CHECKLIST.md) | Reviewers and authors | 20 checkable items, each needing a pointer to real evidence |
| 🕉️ [**CHARTER.md**](CHARTER.md) | Everyone, first | What the method is for: eight principles quoted from the author's charter, what the code does about each, and what it cannot do |
| 📚 [**State-of-the-art report**](docs/SOTA_REPORT_2026-12-14.md) | Reviewers, funders | Dated 14 December 2026, written by Claude (Anthropic): the published state of the art in checkable research, where the method stands against it, the evidence, and the gaps, with 62 references |
| 🧮 [**Ganatri**](docs/GANATRI.md) | Everyone | Where the six habits come from: the everyday Gujarati habit of *ganatri* (reckoning before acting), the author's own account from two books, the history of Gujarat's ledgers and shared accounts, and older Indian practices of counting and checking, with 19 references. Credit and context, not proof |
| 🔁 [**Rerun it yourself**](docs/OUTSIDE_RERUN.md) | Anyone outside the lab | One page: rerun the smallest study on your own machine in about ten minutes, what you should see, and how to report a pass or a failure |
| 📚 [**Wiki**](https://github.com/keyur140/kp26-method/wiki) | Quick readers | Short pages: the six habits, quick start, levels, offline apps, kp26kit reference, FAQ (source in [`wiki/`](wiki/)) |
| 🏛️ [**osf/OSF_REGISTRATION.md**](osf/OSF_REGISTRATION.md) | The record | The registration text, registered as [osf.io/xte3m](https://osf.io/xte3m/) |

## 👋 Hello, KP26 World

New here? Run the smallest complete KP26 project first. It takes about a minute, needs only Python 3.10 or newer, and prints the same numbers on every machine:

```bash
git clone https://github.com/keyur140/kp26-method && cd kp26-method
python examples/hello-kp26-world/hello.py
```

It freezes a plan, flips a seeded coin 1,000 times, proves its counting code on known answers first, writes a report in which every number is traced, and checks that your results are byte-identical to the published ones.

Two more commands finish the picture. `build_app.py` turns the result into an installable offline app (PWA) that checks the SHA-256 of its own files in the browser and refuses a changed update. `break_it.py` then attacks the whole project 34 times on throw-away copies and records what the checks said: **28 attacks detected, 6 missed by the check that was asked**, each miss with what closes it ([the table](examples/hello-kp26-world/evaluation/EVALUATION.md)). Guide: [`examples/hello-kp26-world/`](examples/hello-kp26-world/).

<p align="center"><img src="docs/img/hello-pwa.png" alt="The Hello, KP26 World app running offline on a phone-sized screen: the result, the six habits, a file check with 9 of 9 files matching, and the author's biography" width="300"/></p>

This is a smoke test and a small evaluation of the checks. It is not evidence that the method is better than other ways of working; that needs outside users and a comparison.

## ⚡ The method in one minute

The KP26 Method is a way of doing AI and computational work so that **anyone can check every claim, not just trust it**. None of its habits is new on its own. What it adds is doing **all of them, every time, in code**, so the checks run automatically and cannot be skipped.

```mermaid
flowchart LR
    F["🧊 Freeze the plan<br/>before the data"]:::a --> S["🎲 One master seed<br/>for all randomness"]:::b
    S --> H["🔏 Fingerprint<br/>every file"]:::c
    H --> N["🧮 Code writes<br/>every number"]:::a
    N --> P["✅ Prove it works<br/>on known answers"]:::b
    P --> R["📢 Report everything,<br/>including failures"]:::c
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
```

### The life of a KP26 study

```mermaid
flowchart LR
    A["1 · Plan"] --> B["2 · Build and test"] --> C["3 · Pilot<br/>EXPLORATORY"] --> D["4 · Freeze"]
    D --> E["5 · Register"] --> F["6 · Confirmatory run"] --> G["7 · Report"] --> H["8 · Publish"]
    style D fill:#257de0,color:#fff,stroke:#257de0
    style E fill:#257de0,color:#fff,stroke:#257de0
```

Steps 1 to 3 are where ideas are tried. From step 4 everything is locked: the confirmatory run uses only what was registered, and any change becomes a written deviation.

## 🗺️ Where the method is used

| Project | Kind of work | OSF plan | Master seed | Proof it works first |
|---|---|---|---|---|
| 🌅 [Wake-up Engine](https://github.com/keyur140/wakeup-engine) | Science of science | [H948R](https://doi.org/10.17605/OSF.IO/H948R) | 20261026 | Known-answer gate, 4 of 4 models passed |
| 🧠 [Logic × AI](https://github.com/keyur140/logic-x-ai) | AI evaluation | [6H89J](https://doi.org/10.17605/OSF.IO/6H89J) | 20261026 (dev 7110526) | Synthetic runs on a separate seed |
| 🌱 [Monoculture Alarm](https://github.com/keyur140/monoculture-alarm) | Science of science | [WVUC7](https://doi.org/10.17605/OSF.IO/WVUC7) | 20261025 | Planted effect, placebo, pre-trend |
| 🔭 [Discovery Horizon](https://github.com/keyur140/discovery-horizon) | Science of science (AI forecasting) | [AEVJ8](https://doi.org/10.17605/OSF.IO/AEVJ8) | 20261026 | 96-check pre-freeze audit |
| 🗣️ [Meaning Translator](https://github.com/keyur140/meaning-translator) | AI evaluation | [839BN](https://doi.org/10.17605/OSF.IO/839BN) | 20261025 | Meaning Gate, at least 36 of 40 |
| 🫀 [AI-to-learner: ECG age](https://github.com/keyur140/ai-to-learner-ecg-age) | Health AI | [S8RDX](https://doi.org/10.17605/OSF.IO/S8RDX) | 20261026 (placebo +7) | Synthetic validation, placebo, checks C1 to C17 |
| 🌾 [EARLY-ACT KP26](https://github.com/keyur140/early-act-kp26) | Forecasting | [8EYXK](https://doi.org/10.17605/OSF.IO/8EYXK) | 20261108 | Leakage guards, number checker |
| 🎼 [KeyurTattva Orchestra](https://github.com/keyur140/keyurtattva-orchestra) | Creative AI | [AMBGF](https://doi.org/10.17605/OSF.IO/AMBGF) | seeds 11, 22, 33 | Two pre-study technical checks |
| 🏎️ [fsai-open](https://github.com/keyur140/FS-AI-OPEN) | Engineering software | engineering, no study plan | tracks 0 to 5 | 194 checks, byte-identical reruns |

The full table, with each repo's lock file and checksum file, is in [METHOD.md](METHOD.md#where-the-method-is-used).

**The three newest projects** were still private when METHOD.md was frozen, so it calls them "in development". All three are public now and registered on OSF:

| Project | Kind of work | OSF plan | Master seed | What it adds to the method |
|---|---|---|---|---|
| 🧭 [MEWS](https://github.com/keyur140/MEWS), open migration early-warning | Forecasting for people | [24W5N](https://doi.org/10.17605/OSF.IO/24W5N) | 20261029 | Future-data guard, name-blinding for AI prompts, pinned local AI by SHA-256 digest, triple verification |
| 📚 [Vidya Open](https://github.com/keyur140/Vidya-Open), free offline learning app | Edge-first offline app (PWA) | [2GE6C](https://doi.org/10.17605/OSF.IO/2GE6C) | 20261111 | Signed, learner-controlled offline updates; rebuild to the same bytes; encrypted on-device data |
| 🗺️ [Regional Opportunity Finder](https://github.com/keyur140/regional-opportunity-finder-kp26) | Economic AI with checked numbers | [CSDQ5](https://doi.org/10.17605/OSF.IO/CSDQ5) | 20261028 | Safety policy in code with a log of everything held back; open benchmark with a leaderboard |

**Newer still**, public and on OSF after METHOD.md was frozen:

| Project | Kind of work | OSF plan | Master seed | What it adds to the method |
|---|---|---|---|---|
| 🗜️ [KP26 Shrink](https://github.com/keyur140/kp26-shrink), shrink files and prove what survived | File preservation / codec | [SBDA3](https://doi.org/10.17605/OSF.IO/SBDA3) | — | Recipe-plus-residual containers sealed with SHA-256 and quality gates |
| 🧾 [AI AUDIT ACT KP26](https://github.com/keyur140/AI-Audit-Early-Act-Kp26), EU–UK AI auditing pipeline | AI governance / auditing | [8AP4S](https://doi.org/10.17605/OSF.IO/8AP4S) (results deposit, not a preregistration) | — | Finding duties is not auditing: duties traced to evidence, frozen results |
| 🌍 [KP26 World Ledger](https://github.com/keyur140/kp26-world-ledger), global uncertainty, decisions and forecasts | Decision and forecast ledger | [EJZV4](https://doi.org/10.17605/OSF.IO/EJZV4) | — | Monthly SHA-256 sealed snapshots, forecasts scored against a no-change baseline, null results published |

## 🧰 kp26kit: the method as code

A small Python toolkit with **no dependencies** outside the standard library. It is a reference implementation for new projects; the projects above keep their own registered code, which is frozen and is not changed.

```mermaid
flowchart TB
    subgraph kp26kit
      direction LR
      S["🎲 seeds<br/>master_seed_from_date<br/>sub_seed · assert_disjoint"]:::b
      H["🔏 hashing<br/>sha256_file · write_sums<br/>verify_sums · merkle_root_paths"]:::c
      Z["🧊 freeze<br/>freeze · status<br/>require_freeze"]:::a
      N["🧮 numcheck · report<br/>number_check · render<br/>check_report"]:::a
      G["🛡️ guards<br/>future_leak_check<br/>blind_terms"]:::c
      W["📱 web<br/>release_manifest · check_release<br/>sri · precache_manifest"]:::b
    end
    CLI["python -m kp26kit<br/>seed · sums · verify · merkle · freeze · status · numcheck · render · check-report · release · check-release · sri · precache"] --> kp26kit
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
```

```bash
pip install kp26kit
python -m kp26kit seed 2026-10-26 items                  # sub-seed of master seed 20261026
python -m kp26kit freeze freeze/FREEZE.json PLAN.md --watch "src/*" --label "my study" --date 2026-12-11
python -m kp26kit status freeze/FREEZE.json              # MATCHES_FREEZE or the list of changes
python -m kp26kit sums . && python -m kp26kit verify .   # sha256sum-compatible SHA256SUMS.txt
python -m kp26kit render report.tmpl.md facts.json report.md   # every number from a named output, with a trace
python -m kp26kit check-report report.md facts.json       # no edited, stale or untraced numbers
python -m kp26kit numcheck report.md computed.json       # quick screen for hand-written text
python -m kp26kit release app/version.json 0.2.0 index.html app.js --root app   # offline-app update list
python -m kp26kit check-release version.json --root staged/   # SAFE TO SWITCH or KEEP THE OLD VERSION
```

Run the tests: `pip install -e ".[test]" && python -m pytest -q`. The Wizard's tests use stand-ins for every AI and publishing call, so no test touches the network. The core tests include known-answer vectors (FIPS SHA-256 `abc`, SRI hashes), hand-built path-bound Merkle roots (RFC 6962 layout), added-file detection, traced reports, determinism, byte-reproducible lock files, and "test the tests" checks that a changed plan, an edited lock file and a typed-in number really are caught.

## 🧙 The Wizard: from an idea to a checked, published project

An optional layer on top of `kp26kit`, also with **no dependencies**. An AI model may draft; only the core above may verify.

<p align="center"><img src="docs/img/wizard.svg" alt="A person gives an idea to the Wizard; an optional AI model drafts; a write guard keeps drafts away from locks and hashes; the kp26kit core verifies; publishing waits for the person's click" width="100%"/></p>

```mermaid
flowchart LR
    I["💡 Idea<br/>or a problem from the otla"]:::b --> INIT["🧙 wizard init / otla<br/>plan · code · tests · logs"]:::c
    INIT --> ADV["🩺 wizard advise<br/>read-only next steps"]:::c
    ADV --> BUILD["🤖 wizard build<br/>AI drafts · tests decide<br/>up to 3 fixes"]:::d
    BUILD --> GUARD{"🛡️ write guard<br/>+ fixed rules"}:::c
    GUARD -- "allowed" --> LOCK["🧊 wizard lock<br/>kp26kit core, no AI"]:::a
    GUARD -- "touches a lock or hash" --> NO["⛔ refused,<br/>never saved"]:::e
    LOCK --> RUN["▶️ confirmatory run<br/>refuses if anything changed"]:::a
    RUN --> PUB["🌍 wizard publish<br/>GitHub · OSF · Zenodo · ORCID"]:::b
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
    classDef d fill:#636e72,color:#fff,stroke:#636e72
    classDef e fill:#d63031,color:#fff,stroke:#d63031
```

```bash
python -m kp26kit wizard init my-study --name "My study" --domain forecasting   # plan, code, tests, logs, citation
python -m kp26kit wizard advise                    # read-only: what is missing and what to do next
python -m kp26kit wizard ask "how do I derive seeds"   # answers from the method, the cards and the author's three books
python -m kp26kit wizard otla "hungry stray dogs near the market"   # a community count-and-cost project
python -m kp26kit wizard build "predict next month's price"         # an AI model drafts; tests decide; up to 3 fixes
python -m kp26kit wizard lock                      # freeze plan and code (kp26kit core, no AI)
python -m kp26kit wizard publish                   # check, prepare publish/, then the GitHub / OSF / Zenodo / ORCID steps
python -m kp26kit wizard advise --board            # the same checks, seated as an advisory board, with each seat's questions
python -m kp26kit wizard runs                      # the AI log: what changed between calls, and whether the log is intact
python -m kp26kit wizard hook --install            # run the health check before every git commit (wizard check)
python -m kp26kit wizard wisdom                    # one saying from the author's books, quoted with its source
```

| Guarantee | How |
|---|---|
| 🔒 The AI never writes a lock, a fingerprint or a checksum file | A write guard (only `src/`, `tests/`, `report/`) and fixed code rules; the core never imports the Wizard |
| 🚨 No faked success | No model, no key, a rate limit or a failure prints `[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]` and the manual steps; unrun code is reported as not verified |
| 🕵️ No silent data leak | A warning and a question before every cloud call; e-mails, phone numbers, ID numbers and keys are removed. A local model (Ollama) keeps everything on the machine |
| ✋ Nothing permanent without you | Uploads need a token in an environment variable and the service name typed by you; they create only private repositories and projects, and draft deposits |

<p align="center"><img src="docs/img/otla.svg" alt="Neighbours on the otla, the platform in front of a Gujarati house, talking through a problem: the dogs near the market are hungry" width="100%"/></p>

The AI is optional: with none configured, every command works in manual, template-driven mode. The model is chosen in a git-ignored `wizard_config.json` (Claude over HTTPS with `urllib`, or a local Ollama model). A project's file can pick the model but never where your key is sent: addresses and key settings are read only from your own `~/.kp26kit/wizard_config.json`. Full guide: [`docs/WIZARD.md`](docs/WIZARD.md). The community problem-finding vision: [`docs/OTLA.md`](docs/OTLA.md).

## 🔒 This repository follows its own method

- **Frozen:** `freeze/FREEZE.json` fingerprints the method text (METHOD.md, SEED_STANDARD.md, CHECKLIST.md, ANY_PROJECT.md) and the toolkit code (`src/`, watched, so an added file is caught), with a path-bound Merkle root (METHOD.md, SEED_STANDARD.md and CHECKLIST.md are byte-identical to 1.1.0; ANY_PROJECT.md has two corrected command lines in 1.2.3; the toolkit gained the Wizard in 1.2.0 and was hardened in 1.2.1; the fixes after 1.2.3 changed only the toolkit, so its lock was renewed, last as `1.2.6`). CI runs `python -m kp26kit status freeze/FREEZE.json`, so any change to the method text or the toolkit fails until the lock is renewed openly, with a CHANGELOG entry.
- **Fingerprinted:** `SHA256SUMS.txt` lists every tracked file. CI runs `python -m kp26kit verify . --strict`, and anyone can run `sha256sum -c SHA256SUMS.txt`.
- **Hardened, and honest about it:** [`SECURITY.md`](SECURITY.md) states what is trusted, what is treated as hostile (project settings, lock files, manifests, AI-written code), the 20 rules the code must keep and the test for each, and what is still not protected. 107 adversarial tests run in CI.
- **Reported:** [`ISSUES.md`](ISSUES.md) lists every known problem and limit of the method, the toolkit, the Wizard and the Otla module, including what is not tested against live services. Fixed issues stay in the list.
- **Tested:** the test suite runs on every push and pull request; OpenSSF Scorecard checks the supply chain weekly.
- **Anchored outside the repo:** the v1.0.0 root is in the OSF registration and the Zenodo archive; the releases v1.1.0 to v1.2.3 and v1.2.6 also carry a signed build attestation (Sigstore) for the package, the lock file and the checksum list. v1.2.4 and v1.2.5 were made by hand and have no such package on GitHub (ISSUES K19). The files on PyPI carry the signed publish attestation of PyPI. Check a GitHub package with `gh attestation verify kp26-method-v1.2.6.zip --repo keyur140/kp26-method`.

## ⚖️ Licence

| Part | Licence |
|---|---|
| Code (`src/`, `tests/`, `tools/`, workflows) | **AGPL-3.0-only** ([`LICENSE`](LICENSE)), or a paid commercial licence ([`COMMERCIAL.md`](COMMERCIAL.md)) |
| The method documents, diagrams, checklist, `docs/`, the Wizard's knowledge cards and the author's three books in `src/kp26kit/wizard/knowledge/` | **CC BY-NC-ND 4.0** ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)), or a paid commercial licence ([`COMMERCIAL.md`](COMMERCIAL.md)) |

Both parts are **dual-licensed**: free under an open licence, or under a paid commercial licence from KP26 Research Lab. The documents may be shared unchanged and non-commercially, with credit. Applying the method's practices in your own work needs no licence; please cite it. See [`NOTICE.md`](NOTICE.md).

## 📝 How to cite

PATEL, K. S. (2026). *The KP26 Method: a blueprint for checkable AI and computational research* (Version 1.0.0). KP26 Research Lab. https://doi.org/10.5281/zenodo.25094075. See [`CITATION.cff`](CITATION.cff); the OSF registration is https://osf.io/xte3m/, and every later GitHub release gets its own Zenodo DOI.

Each release has its own Zenodo DOI:

| Version | Zenodo DOI |
|---|---|
| v1.2.6 | [10.5281/zenodo.25662229](https://doi.org/10.5281/zenodo.25662229) |
| v1.2.5 | [10.5281/zenodo.25660681](https://doi.org/10.5281/zenodo.25660681) |
| v1.2.4 | [10.5281/zenodo.25659992](https://doi.org/10.5281/zenodo.25659992) |
| v1.2.3 | [10.5281/zenodo.25331502](https://doi.org/10.5281/zenodo.25331502) |
| v1.2.2 | [10.5281/zenodo.25199054](https://doi.org/10.5281/zenodo.25199054) |
| v1.2.1 | [10.5281/zenodo.25186407](https://doi.org/10.5281/zenodo.25186407) |
| v1.2.0 | [10.5281/zenodo.25177589](https://doi.org/10.5281/zenodo.25177589) |
| v1.1.0 | [10.5281/zenodo.25102987](https://doi.org/10.5281/zenodo.25102987) |
| v1.0.0 | [10.5281/zenodo.25094075](https://doi.org/10.5281/zenodo.25094075) |

OSF registration of v1.0.0: [10.17605/OSF.IO/XTE3M](https://doi.org/10.17605/OSF.IO/XTE3M).

## 🤖 AI assistance

Code and documents were drafted with an AI assistant (Claude, by Anthropic) under the author's direction. The method, its rules and every design decision are the author's, and every fact about the nine repositories was checked against their public code.

---

KP26 Research Lab is the author's personal research name; it is not a registered company. Contact: [kp26.research.lab@gmail.com](mailto:kp26.research.lab@gmail.com)
