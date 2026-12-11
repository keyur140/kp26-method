# KP26 Method checklist (version 1.1.0)

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.*

Use this list to check any project against the method. Each item is **yes / no / not applicable**, and each
"yes" must point to a file, a command or a link that anyone can open. A claim without a pointer counts as "no".
The score is the number of "yes" items out of the items that apply. Report it with its pointers, never alone.

| # | Habit | Item | Evidence to point to |
|---|---|---|---|
| 1 | 🧊 Freeze | The plan (questions, tests, pass/fail rules) is written before confirmatory data is opened | plan file and its date |
| 2 | 🧊 Freeze | A lock file stores SHA-256 fingerprints of the plan, config and code, covers whole folders so added files are caught, and its root is also recorded outside the repository (registration, archive or signed attestation) | `FREEZE.json` / `LOCK.json` + the outside record |
| 3 | 🧊 Freeze | A `status` command prints `MATCHES_FREEZE` or lists what changed | command |
| 4 | 🧊 Freeze | The confirmatory command refuses to start if the freeze is broken | code line + test |
| 5 | 🧊 Freeze | The plan is registered publicly with a timestamp (OSF or similar) | DOI |
| 6 | 🎲 Seeds | One master seed, written in the config and the registration | config line |
| 7 | 🎲 Seeds | Every other seed is derived from it by a written rule | code + [`SEED_STANDARD.md`](SEED_STANDARD.md) |
| 8 | 🎲 Seeds | Development data uses a separate seed, with a no-overlap self-check | config + self-check |
| 9 | 🎲 Seeds | Runs save the seeds they used | run folder |
| 10 | 🔏 Fingerprints | Every tracked file is listed in one checksum file | `SHA256SUMS` |
| 11 | 🔏 Fingerprints | CI fails if a checksum is wrong | workflow |
| 12 | 🔏 Fingerprints | Each run writes a manifest (config fingerprint, seeds, versions, hardware) | `manifest.json` |
| 13 | 🔏 Fingerprints | Each release is archived with its own DOI (Zenodo or similar) | DOI |
| 14 | 🧮 Code writes numbers | Every number in reports, tables and figures is produced by code from run outputs | report script |
| 15 | 🧮 Code writes numbers | Every number is traced to a named output (rendered from placeholders with a trace), or at least screened by a number checker | trace file or check |
| 16 | ✅ Proof first | A known-answer or planted-effect check passes before real results count | test or gate output |
| 17 | ✅ Proof first | A null or placebo check finds nothing when nothing is there | test output |
| 18 | ✅ Proof first | Automated tests run on every change | CI badge |
| 19 | 📢 Report all | `DECISIONS`, `DEVIATIONS` and `ISSUES` logs are public | the three files |
| 20 | 📢 Report all | Unsupported or failed results are reported as prominently as supported ones | report section |

**For projects without a hypothesis** (software, data pipelines, engineering), items 1, 4, 5, 17 and 20 often
become "not applicable" or change meaning: see [`ANY_PROJECT.md`](ANY_PROJECT.md).

A CI job that checks these items automatically, and a badge that is only shown when it passes, are planned
but not built yet.
