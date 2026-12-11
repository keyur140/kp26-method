# KP26 Seed Standard (version 1.1.0)

**KEYUR SHAILESHKUMAR PATEL**, KP26 Research Lab (independent) · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)
*Conducted independently; not an official Brunel University London project. Licence: CC BY-NC-ND 4.0, or a commercial licence.*

This standard writes down the seed rules that the nine KP26 repositories already follow in their own code
(see [`METHOD.md`](METHOD.md), section 2), so that a new project can follow them from day one.
`kp26kit.seeds` implements it.

```mermaid
flowchart TD
    M["🗓️ Master seed<br/>= freeze date YYYYMMDD<br/>e.g. 20261026"]:::m
    M -->|"SHA-256('20261026:items')"| S1["items seed"]:::s
    M -->|"SHA-256('20261026:learner:3')"| S2["learner 3 seed"]:::s
    M -->|"documented offset, e.g. +7"| S3["placebo stream"]:::s
    D["🧪 Development seed<br/>separate number, never derived<br/>from the master seed"]:::d
    D --> P["pilot / practice / synthetic data"]:::d
    S1 -. "self-check: no item in both" .- P
    classDef m fill:#257de0,color:#fff,stroke:#257de0
    classDef s fill:#e8f1fc,color:#123,stroke:#257de0
    classDef d fill:#f47230,color:#fff,stroke:#f47230
```

| Rule | What it says | Where it is already used |
|---|---|---|
| **S1. One master seed** | Each study has one master seed: the date the design was frozen, written `YYYYMMDD`. It goes in the config and in the registration, and never changes after registration. | Monoculture Alarm and Meaning Translator `20261025`, Logic × AI, Discovery Horizon, Wake-up Engine and ECG `20261026`, EARLY-ACT `20261108` |
| **S2. Derived sub-seeds** | Every other seed is derived from the master seed and a stream name: first 8 bytes of SHA-256 of `"<master>:<stream>:..."`, big-endian, modulo 2³². NumPy `SeedSequence([master, ...])` is an accepted alternative if written in the config. | `config.sub_seed` (SHA-256) and `SeedSequence` in the existing repos |
| **S3. Two kinds of data, two seeds** | Development data (pilots, practice items, synthetic checks) uses a separate seed that is *not* derived from the master seed. A self-check confirms that no development item equals a registered item. | Logic × AI: registered `20261026`, development `7110526`, self-check C8 |
| **S4. Offsets only by written rule** | If a study needs extra streams by offset, the offset rule is written in the config and the registration. | ECG: placebo = master + 7 (`20261033`), teachers = master + 1000 × k |
| **S5. Several seeds when luck could decide** | If one seed could carry a claim, the result is repeated over a fixed, pre-stated list of seeds. | fsai-open tracks 0 to 5; Orchestra generation seeds 11, 22, 33 |
| **S6. Seeds are saved** | Every run writes the seeds it used (for example `inputs/seeds.json` or the run manifest), so any single unit can be rebuilt alone. | run manifests and seed files in the study repos (for example `inputs/seeds.json`) |

## What a seed guarantees, and what it does not

| Property | Guaranteed by these rules? |
|---|---|
| The same master seed and stream name give the same sub-seed, on any machine | ✅ Yes (pure SHA-256 arithmetic) |
| Development and registered data never share a seed or an item | ✅ Yes, if the S3 self-check runs |
| The same seed gives the same numbers on another library version, random-number generator, CPU or GPU, thread count or AI model build | ❌ No. That needs the environment pinned too: package versions, model revisions or digests, Docker, and deterministic settings (for AI models: temperature 0 and a fixed seed) |
| A result does not depend on one lucky seed | Only with rule S5 (several pre-stated seeds) |

So the standard makes the *random choices* reproducible. Exact end-to-end reruns are a separate claim, shown by
actually rerunning on a second machine.

## In code

```python
from kp26kit import master_seed_from_date, sub_seed, assert_disjoint

MASTER = master_seed_from_date("2026-10-26")     # 20261026  (S1)
items_seed = sub_seed(MASTER, "items")           # S2
learner_seed = sub_seed(MASTER, "learner", 3)    # S2
DEV_SEED = 7110526                               # S3: written in the config, not derived
assert_disjoint(dev_items, registered_items)     # S3 self-check, raises SeedCollision
```

Command line: `python -m kp26kit seed 2026-10-26 items`.
