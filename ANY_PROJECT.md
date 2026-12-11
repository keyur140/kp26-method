# Using the KP26 Method for any kind of project

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.*

The method was built for research studies, but its six habits are not about research. They are about one
question that every project has: **"How can someone else check this without trusting me?"** That question
applies to a scientific study, a machine-learning model, a benchmark, a data dashboard, a piece of safety
software, a simulation or an edge-first app that runs offline on people's own devices.

The nine KP26 repositories already cover very different kinds of work, which is the best evidence so far
that the habits travel:

```mermaid
mindmap
  root((KP26 Method))
    Science of science
      Wake-up Engine
      Discovery Horizon
      Monoculture Alarm
    AI evaluation
      Logic × AI
      Meaning Translator
    Health AI
      AI-to-learner ECG age
    Forecasting for people
      EARLY-ACT food prices
    Creative AI
      KeyurTattva Orchestra
    Engineering software
      fsai-open autonomous racing
```

## Step 1. Which path is your project on?

```mermaid
flowchart TD
    Q{"Does the project make a claim<br/>that data could prove wrong?"}
    Q -->|"Yes: a hypothesis, a benchmark score,<br/>a forecast, a comparison"| S["🔬 Study path<br/>all six habits, full freeze<br/>and public registration"]
    Q -->|"No: it builds something that<br/>must work as specified"| E["🛠️ Engineering path<br/>freeze = release fingerprint,<br/>known answers = specification tests"]
    S --> L["Pick a level below"]
    E --> L
    style S fill:#257de0,color:#fff,stroke:#257de0
    style E fill:#f47230,color:#fff,stroke:#f47230
    style Q fill:#ffffff,stroke:#5f6b7a
```

fsai-open is the worked example of the engineering path: it has no hypothesis and no OSF plan, but it has
seeded tracks (0 to 5), a release fingerprint with a Merkle root, byte-identical reruns in `verify.py`, and
194 automated checks.

## Step 2. Pick a level

You do not have to do everything on day one. Each level includes the one before it.

```mermaid
flowchart LR
    L1["🥉 Level 1 · Checkable<br/>fingerprints + tests + seeds"] --> L2["🥈 Level 2 · Honest<br/>code writes every number,<br/>known-answer checks,<br/>three public logs"] --> L3["🥇 Level 3 · Registered<br/>freeze + public registration<br/>+ archived releases"]
    style L1 fill:#00b894,color:#fff,stroke:#00b894
    style L2 fill:#257de0,color:#fff,stroke:#257de0
    style L3 fill:#f47230,color:#fff,stroke:#f47230
```

| Level | Checklist items ([`CHECKLIST.md`](CHECKLIST.md)) | Typical effort |
|---|---|---|
| 🥉 1 · Checkable | 6, 7, 9, 10, 11, 18 | an afternoon with `kp26kit` |
| 🥈 2 · Honest | plus 8, 12, 14, 15, 16, 17, 19, 20 | part of normal development |
| 🥇 3 · Registered | plus 1, 2, 3, 4, 5, 13 | a planning step before the main run |

## Step 3. What each habit means for your kind of work

| Habit | 🔬 Research study | 🤖 ML model or benchmark | 🛠️ Software / engineering | 📊 Data pipeline or dashboard | 🧪 Simulation |
|---|---|---|---|---|---|
| 🧊 **Freeze first** | Register hypotheses, tests and pass/fail rules before opening data | Freeze the test split, metric and model list before the final evaluation | Freeze the specification and acceptance tests for a release | Freeze the metric definitions and source list | Freeze parameters and scenarios before the reported runs |
| 🎲 **One master seed** | Sampling, assignment, bootstrap | Weight init, data order, augmentation, sampling from the model | Test inputs, fuzzing, randomized tracks | Any sampling or synthetic test data | Initial conditions, noise |
| 🔏 **Fingerprint everything** | Plan, code, data snapshot, outputs | Dataset files, checkpoints, prompt files, predictions | Source tree and release artefacts (Merkle root) | Raw extracts and published tables | Config and output traces |
| 🧮 **Code writes every number** | Report tables and sentences | Leaderboard tables and paper numbers | Performance and coverage reports | Every figure on the dashboard | Plots and summary tables |
| ✅ **Proof it works first** | Planted-effect and placebo checks | Known-answer items; a random model must score at chance | Specification tests, byte-identical reruns | Totals reconcile against a known source | Analytic cases with known solutions |
| 📢 **Report everything** | Nulls, deviations, issues | Failed runs, all seeds, not just the best | Known bugs and limits | Data gaps and changes in definitions | Unstable or diverged runs |

## Step 4. Start a new project in five commands

```bash
pip install "git+https://github.com/keyur140/kp26-method"          # kp26kit, no other dependencies
python -m kp26kit seed 2026-12-11 data                               # a named sub-seed of today's master seed
python -m kp26kit freeze freeze/FREEZE.json PLAN.md config.yaml \
       --label "my-study v1" --date 2026-12-11 --master-seed 20261211  # freeze the plan
python -m kp26kit status freeze/FREEZE.json                          # MATCHES_FREEZE or what changed
python -m kp26kit sums . && python -m kp26kit verify .               # fingerprint every tracked file
```

And in the code of the confirmatory or release command:

```python
from kp26kit import require_freeze, number_check

require_freeze(".", "freeze/FREEZE.json")      # refuses to run if the plan changed
bad = number_check(report_text, computed_values, allowed=["2026"])
assert not bad, f"numbers not computed by code: {bad}"
```

## Edge-first and offline apps (PWAs)

An edge-first app runs on the user's own device and keeps working with no network: a Progressive Web App
whose service worker caches the app, its content and sometimes a small on-device model. Here the question
"can someone check this without trusting me?" becomes **"is the code and content on this device exactly what
was released?"** The six habits map onto it directly:

```mermaid
flowchart LR
    subgraph REL["🏷️ Release (build machine)"]
      direction TB
      B1["🧊 Freeze the release:<br/>lock file of source, content<br/>and model files"]:::a
      B2["🔏 precache.json:<br/>every file + SHA-256,<br/>one Merkle root"]:::c
      B3["🔐 SRI hashes on<br/>every script tag"]:::c
      B1 --> B2 --> B3
    end
    subgraph DEV["📱 Device (offline)"]
      direction TB
      D1["Service worker caches<br/>files by revision"]:::b
      D2["App can show its<br/>Merkle root on an About page"]:::b
      D1 --> D2
    end
    B3 -->|"publish once"| D1
    D2 -. "anyone compares with<br/>the published root" .-> B2
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6c5ce7,color:#fff,stroke:#6c5ce7
    classDef c fill:#f47230,color:#fff,stroke:#f47230
```

| Habit | In an edge-first, offline app |
|---|---|
| 🧊 **Freeze first** | Freeze each release: source, content packs and any on-device model files in a lock file; tag the release |
| 🎲 **One master seed** | Seed every randomized test, quiz shuffle or synthetic test data, so a reported bug can be replayed exactly |
| 🔏 **Fingerprint everything** | A precache manifest with the SHA-256 of every file (`python -m kp26kit precache`), Subresource Integrity on scripts (`python -m kp26kit sri`), and one Merkle root per release that the app can display |
| 🧮 **Code writes every number** | Size, load-time and offline-coverage figures in release notes come from the build and test output, not by hand |
| ✅ **Proof it works first** | Automated tests that load the app with the network switched off and check that every precached file is served with the right hash |
| 📢 **Report everything** | Known offline gaps, device limits and failed release checks are listed in ISSUES |

```bash
python -m kp26kit precache dist/precache.json index.html app.js styles.css content/pack1.json --root dist --base-url /
python -m kp26kit sri dist/app.js          # sha384-... for <script src="app.js" integrity="...">
```

The `entries` list in `precache.json` is in the `{url, revision}` form that Workbox's `precacheAndRoute`
accepts; a hand-written service worker can read the same file.

## What the method cannot do for you

It makes a project **checkable**; it does not make it **right**. A frozen weak design is still weak,
fingerprints prove sameness and not correctness, and nothing replaces someone outside the project rerunning
it. See *Honest limits* in [`METHOD.md`](METHOD.md).
