# The six habits

None of the habits is new on its own. What the KP26 Method adds is doing **all of them, every time, in code**,
so the checks run automatically and cannot be skipped.

| # | Habit | What it means | How code enforces it |
|---|---|---|---|
| 1 | 🧊 **Freeze the plan first** | Questions, tests and pass/fail rules are written and registered before the real data is opened | A lock file of SHA-256 fingerprints; `status` says `MATCHES_FREEZE` or lists changes; the confirmatory command refuses to run on a broken freeze |
| 2 | 🎲 **One master seed** | All randomness comes from one number, usually the freeze date; development data has its own seed | Sub-seeds derived by SHA-256; a self-check that no development item equals a registered item |
| 3 | 🔏 **Fingerprint everything** | Every file gets a SHA-256 fingerprint; runs write manifests; releases get a Merkle root | `sha256sum -c` or the project's `verify`; CI fails on any mismatch |
| 4 | 🧮 **Code writes every number** | No result is typed by hand | Reports are generated; a number checker rejects numbers the code did not compute |
| 5 | ✅ **Prove it works first** | The pipeline must find a planted answer, and find nothing when nothing is there | Known-answer gates, synthetic validation, placebos |
| 6 | 📢 **Report everything** | Nulls, deviations and known problems are published | Public `DECISIONS`, `DEVIATIONS` and `ISSUES` logs |

**The life of a study:** Plan → Build and test → Pilot (EXPLORATORY) → **Freeze** → **Register** → Confirmatory
run → Report → Publish. From the freeze on, any change becomes a written deviation.

**Honest limit:** the method makes claims *checkable*, not *true*. See "Honest limits" in
[METHOD.md](https://github.com/keyur140/kp26-method/blob/main/METHOD.md#honest-limits).
