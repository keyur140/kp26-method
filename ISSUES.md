# 🐞 Known issues and limits

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.*

The method's sixth habit is to report everything, including known problems. This is that record for this
repository. Each row says what the problem is, who it affects, and where it stands. Rows are never deleted:
a fixed issue stays, marked fixed, with the version that fixed it. New problems are welcome as
[GitHub issues](https://github.com/keyur140/kp26-method/issues) and are added here when confirmed.

| Status | Meaning |
|---|---|
| 🔴 Open | Known, not fixed |
| 🟡 Limit | A limit of the design; documented, not planned to change soon |
| 🟢 Fixed | Fixed in the version named |

## The method

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| M1 | 1.0.0 | 🔴 Open | No KP26 study has yet been rerun end to end by someone outside the lab. | The method makes claims checkable; an outside check has not happened yet. This is the top priority. |
| M2 | 1.0.0 | 🟡 Limit | The method makes claims checkable, not true. Fingerprints prove sameness, not correctness. | A frozen, verified study can still be wrong. |
| M3 | 1.0.0 | 🟡 Limit | A lock file cannot vouch for itself. | Always compare the lock's Merkle root with an outside record (OSF, Zenodo, signed attestation). |
| M4 | 1.0.0 | 🟡 Limit | A seed fixes the derivation, not the whole run. | Other library versions, hardware or model builds can give different numbers. Pin versions and collect reruns. |
| M5 | 1.0.0 | 🔴 Open | The CI job and badge that would score a project against the 20-item checklist are planned, not built. | The checklist is filled in by hand for now. |
| M6 | 1.2.0 | 🔴 Open | The OSF registration covers v1.0.0 only. v1.1.0 and v1.2.0 are not yet registered or linked as updates. | Cite v1.0.0 for the registered text; later versions are anchored by GitHub releases, Zenodo and signed attestations. |

## kp26kit core

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| K1 | 1.0.0 | 🟢 Fixed in 1.1.0 | A freeze did not notice files added after it. | Use `watch` folders; locks are version 2. |
| K2 | 1.0.0 | 🟢 Fixed in 1.1.0 | Merkle roots did not bind file paths (rule `kp26-v1`). | Use rule `kp26-v2`; `kp26-v1` is kept only to check v1.0.0 records. |
| K3 | 1.0.0 | 🟡 Limit | `number_check` is a screen: a correct value from the wrong metric passes. | Prefer `render` and `check-report`, which bind each number to a named output. |
| K4 | 1.1.0 | 🟡 Limit | `watch` patterns use `fnmatch`, where `*` also crosses folders. | `src/*` covers everything under `src/`, which is usually what you want; there is no "this folder only" pattern. |

## The Wizard (new in 1.2.0)

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| W1 | 1.2.0 | 🔴 Open | The Claude, Ollama, GitHub, OSF and Zenodo calls are tested against stand-ins, never the live services. | A service may answer differently. Try Zenodo's sandbox first and report what breaks. |
| W2 | 1.2.0 | 🔴 Open | Nobody outside the lab has used the Wizard end to end. | Expect rough edges. |
| W3 | 1.2.0 | 🟡 Limit | The write guard and the fixed code rules are screens, not a sandbox. 1.2.1 added a syntax-tree check and a cleaned environment; it is still not isolation (see S8). | They catch plain cases. Read AI-written code and run it only where it can do no harm. |
| W4 | 1.2.0 | 🟡 Limit | The redaction of cloud prompts is a pattern screen, not encryption. Names and free text are not reliably caught. | Do not paste raw, sensitive data. Use a local model for private material. |
| W5 | 1.2.0 | 🟡 Limit | Passing tests after the self-healing loop shows the code runs and meets its own checks, not that the idea is right. | A person must read the code before freezing it. |
| W6 | 1.2.0 | 🟡 Limit | `wizard ask` uses keyword search (BM25), not meaning. | Ask with the words the text would use. |
| W7 | 1.2.0 | 🔴 Open | The books in the knowledge base are plain text taken from the printed layout: line breaks, page numbers and some joined words remain, and illustrations are missing. | Quoted passages can look uneven. The published editions are the reference. |
| W8 | 1.2.0 | 🔴 Open | `study.yaml` is read by a small built-in reader that accepts only flat `key: value` lines and simple lists. | Nested YAML is refused with an error instead of being guessed at. |
| W9 | 1.2.0 | 🔴 Open | The request to Claude asks for server-side fallbacks, a beta feature of the API. | If your account rejects it (HTTP 400), set `"fallbacks": null` in `wizard_config.json`. |
| W10 | 1.2.0 | 🔴 Open | The Wizard's messages and templates are in English only. | Gujarati and Hindi are wanted for the Otla module; not built. |

## The Otla module (new in 1.2.0)

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| O1 | 1.2.0 | 🔴 Open | The templates have not been reviewed by people who run community or animal-welfare projects. | Treat them as a careful starting point, not expert guidance. Ask local experts. |
| O2 | 1.2.0 | 🔴 Open | There is no phone-friendly or offline form for entering counts. | Counts are typed into `data/raw/counts.csv` by hand. |
| O3 | 1.2.0 | 🟡 Limit | The count-and-cost template fits problems that can be counted and priced. | Other kinds of problem need their own plan and code. |

## Security review of 1.2.0 (source-code audit, 2026-12-14)

An adversarial review of commit `42d5618` found the problems below. Each was checked against the code before it
was fixed, and each fix has tests in `tests/test_security.py`. The rules are in [`SECURITY.md`](SECURITY.md).

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| S1 | 1.2.0 | 🟢 Fixed in 1.2.1 | A project's `wizard_config.json` could set the address the API key was sent to, the environment variable it was read from, and switch redaction off. It could also point the "local" model at another computer, which skipped the cloud warning (found while fixing). | If you ran the 1.2.0 Wizard with a key inside a project you did not write, check that project's `wizard_config.json`; if it set `api_url`, revoke the key. Upgrade. |
| S2 | 1.0.0 | 🟢 Fixed in 1.2.1 | `check_release` followed `../` and absolute paths in a manifest, and accepted an empty manifest as safe. | Offline-app updates checked with older versions could be passed by a hostile manifest. |
| S3 | 1.0.0 | 🟢 Fixed in 1.2.1 | `freeze`, `status`, `write_sums` and `verify_sums` followed paths outside the project. Unknown lock versions were not refused, and an unknown Merkle rule was read as `kp26-v1`. | A hostile lock or checksum file could make the tool read other files or look valid. |
| S4 | 1.0.0 | 🟢 Fixed in 1.2.1 | Packaging followed symbolic links, so a link could pull an outside file into a zip. | Check any package built from a project you did not write. |
| S5 | 1.2.0 | 🟢 Fixed in 1.2.1 | Library calls with no `confirm` function sent to the cloud without asking. The command line always asked. | Only code that imported the Wizard directly was affected. |
| S6 | 1.2.0 | 🟢 Fixed in 1.2.1 | `.env` and `wizard_config.json` were left out of packages only at the top level. | Nested secret files could be packaged. A content scan now also runs. |
| S7 | 1.2.0 | 🟢 Fixed in 1.2.1 | Requests with a key or token would follow an HTTP redirect; a Zenodo answer could name any upload address. | Found while fixing S1. |
| S8 | 1.2.0 | 🟡 Limit | AI-written code runs on your computer. 1.2.1 removes keys from its environment and screens the syntax tree, but there is no container or network block. | Run unread code in a container or virtual machine. An isolated backend is planned, not built. |
| S9 | 1.2.1 | 🔴 Open | The fixes in 1.2.1 have not been reviewed by anyone independent of the author. | Treat "hardened" as a claim to check. Reviews are welcome. |
| S10 | 1.0.0 | 🟢 Fixed in 1.2.1 | `future_leak_check` missed past features that only appear, or vanish, when future data changes. | Rerun the guard on pipelines that add or drop features. It remains a targeted test, not a proof. |
| S11 | 1.0.0 | 🟢 Fixed in 1.2.1 | `sub_seed(m, "a:b")` and `sub_seed(m, "a", "b")` gave the same seed. | Names with `:` are now refused. No existing seed changes. SEED_STANDARD.md (frozen) will say so in the next method version. |
| S12 | 1.0.0 | 🟢 Fixed in 1.2.1 | `number_check` read `1e3` as the number 1. | Recheck reports that use scientific notation. |
| S13 | 1.1.0 | 🟢 Fixed in 1.2.1 | `check_report` trusted the shape of the trace file. | Freeze the report, its trace, the template and the facts together: a trace cannot vouch for itself. |
| S14 | 1.0.0 | 🟡 Limit | Path checks are made at one moment; a file swapped for a link between check and read (a race) is not stopped. | Do not run kp26kit on a folder an untrusted program is rewriting. |
| S15 | 1.2.0 | 🟡 Limit | A project's `knowledge/` folder and PLAN.md go into AI prompts, so a hostile project can try to steer the model. | The write guard, the code screen and reading the code are the defence. |
