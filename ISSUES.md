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
| W3 | 1.2.0 | 🟡 Limit | The write guard and the fixed code rules are screens, not a sandbox. | They catch plain cases. Read AI-written code and run it only where it can do no harm. |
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
