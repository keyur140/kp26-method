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
| M1 | 1.0.0 | 🔴 Open | No KP26 study has yet been rerun end to end by someone outside the lab. | The method makes claims checkable; an outside check has not happened yet. This is the top priority. From 1.2.3 a one-page procedure for doing it is in [`docs/OUTSIDE_RERUN.md`](docs/OUTSIDE_RERUN.md). |
| M2 | 1.0.0 | 🟡 Limit | The method makes claims checkable, not true. Fingerprints prove sameness, not correctness. | A frozen, verified study can still be wrong. |
| M3 | 1.0.0 | 🟡 Limit | A lock file cannot vouch for itself. | Always compare the lock's Merkle root with an outside record (OSF, Zenodo, signed attestation). |
| M4 | 1.0.0 | 🟡 Limit | A seed fixes the derivation, not the whole run. | Other library versions, hardware or model builds can give different numbers. Pin versions and collect reruns. |
| M5 | 1.0.0 | 🔴 Open | The CI job and badge that would score a project against the 20-item checklist are planned, not built. | The checklist is filled in by hand for now. |
| M6 | 1.2.0 | 🔴 Open | The OSF registration covers v1.0.0 only. v1.1.0 to v1.2.6 are not yet registered or linked as updates. | Cite v1.0.0 for the registered text; later versions are anchored by GitHub releases, Zenodo and signed attestations. |
| M7 | 1.2.3 | 🟡 Limit | `docs/GANATRI.md` links the method to the Gujarati habit of *ganatri* and to older Indian practices of counting and checking. It is the author's account plus published history. | It gives credit and context. It is not evidence that the method works, and it claims no descent from the texts it cites. |
| M8 | 1.2.3 | 🔴 Open | Nobody has tested whether KP26 works better than other ways of working. A fair test compares three groups on the same tasks: usual practice, existing reproducibility tools, and KP26. | It would have to be run by people outside the lab, with the measures fixed first. Until then, no claim of being better is made. |

## kp26kit core

| # | Since | Status | Issue | What it means for you |
|---|---|---|---|---|
| K1 | 1.0.0 | 🟢 Fixed in 1.1.0 | A freeze did not notice files added after it. | Use `watch` folders; locks are version 2. |
| K2 | 1.0.0 | 🟢 Fixed in 1.1.0 | Merkle roots did not bind file paths (rule `kp26-v1`). | Use rule `kp26-v2`; `kp26-v1` is kept only to check v1.0.0 records. |
| K3 | 1.0.0 | 🟡 Limit | `number_check` is a screen: a correct value from the wrong metric passes. | Prefer `render` and `check-report`, which bind each number to a named output. |
| K4 | 1.1.0 | 🟡 Limit | `watch` patterns use `fnmatch`, where `*` also crosses folders. | `src/*` covers everything under `src/`, which is usually what you want; there is no "this folder only" pattern. |
| K5 | 1.1.0 | 🟡 Limit | The Merkle root in a lock file covers the frozen files, not the other fields of the lock. The master seed written in the lock can be changed and `status` still says MATCHES_FREEZE. Found by the Hello World evaluation (line 10). | The change is caught when the lock file itself is fingerprinted (`SHA256SUMS.txt`) and by a rerun, because the numbers change. Compare the whole lock file, not only the root, with your outside record. A fix needs a new lock version, so it is planned for a later release. |
| K6 | 1.1.0 | 🟡 Limit | A freeze reports added files only in the folders it was told to watch. Found by the Hello World evaluation (line 5). | Put every folder that matters in `watch`, and fingerprint the whole repository with `sums`. |
| K7 | 1.2.2 | 🟡 Limit | The Hello World app is not signed. Someone who can replace every file on the server, the release list included, can serve a different app that checks out against its own list. | The app's in-browser check proves the files match the list, not who wrote the list. Compare `version.json` with the copy in the repository or the release. |
| K8 | 1.2.2 | 🟡 Limit | The browser checks of the Hello World app (offline use, in-browser file check, refused update) were run by hand with a script on Chromium on 2026-12-14, not in CI and not on Safari or Firefox. | The Python side of the same rule (`check_release`) runs in CI. Other browsers may behave differently. |
| K9 | 1.2.2 | 🟡 Limit | The 34 attacks in the Hello World evaluation were chosen by the author and an AI assistant. | It is a self-test, not an outside review. It shows what the checks do on the cases tried, not that no other attack works. |
| K10 | 1.1.0 | 🟢 Fixed in 1.2.3 | `precache_manifest` (the file list of an offline app) still computed its Merkle root with the older rule `kp26-v1`, which does not bind file names. Found by a read-only review by another AI model, which the author asked for. | It now uses rule `kp26-v2`, like a freeze, and says so in a `merkle_rule` field. The root of an existing list changes when it is rebuilt; the `{url, revision}` entries do not. |
| K11 | 1.0.0 | 🟢 Fixed in 1.2.3 | ANY_PROJECT.md and the wiki showed `release app/version.json ... --root app` and `precache dist/precache.json ... --root dist`. The output name is read inside `--root`, so these wrote to `app/app/` and `dist/dist/` or failed. | The documents now show `version.json` and `precache.json`. The code did not change; a test runs the documented commands. |
| K12 | 1.0.0 | 🟢 Fixed in 1.2.4 | `number_check` and `check_report` did not see a number without its leading zero (`.5`). | A hand-typed `.5` could pass as "every number traced". Recheck reports that write decimals this way. |
| K13 | 1.1.0 | 🟢 Fixed in 1.2.4 | `render` and `check_report` accepted a text fact with a number in it ("99%"), and formats that change a number (`9>4` shows 5 as 9995) or make a huge text. | A fact is now a number, or text with no digit. Only plain number formats are accepted. |
| K14 | 1.0.0 | 🟢 Fixed in 1.2.4 | `freeze` and `write_sums` could write their file outside the project, and `freeze` accepted any label, date and seed ("banana"). | Both are refused before anything is written. |
| K15 | 1.0.0 | 🟢 Fixed in 1.2.4 | A checksum file lost spaces at the start or end of a file name, and `precache_manifest` did not encode a space, `#`, `?` or `%` in a URL. | Ordinary names were never affected. |
| K16 | 1.0.0 | 🟡 Limit | `sub_seed(m, 1)` and `sub_seed(m, "1")` give the same seed, because both are written "1". Changing the formula would change every existing seed. | Use words as stream names, or one form throughout. |
| K17 | 1.0.0 | 🔴 Open | The tests run on Linux only. Windows and macOS are not tested automatically. | The Windows file-name rules added after 1.2.3 are tested by simulation, not on Windows. |
| K18 | 1.2.4 | 🟢 Fixed in 1.2.6 | The page on PyPI was the README of this repository. There, 23 of its links and three pictures did not work, four diagrams were shown as code, and it said that the package was also on GitHub Packages, which it never was. | The code was not affected. The package now has a page of its own ([`docs/PYPI.md`](docs/PYPI.md)). A test checks its links and runs its commands. |
| K19 | 1.2.4 | 🟡 Limit | The GitHub releases v1.2.4 and v1.2.5 were made by hand. They have no package zip, no checksum and no signed build attestation, and their `CITATION.cff` names 1.2.3. | Use 1.2.6. Releases are made by the workflow `release`, which stops when a check fails, and a test now compares the version on every page. |

## The Wizard (new in 1.2.0)

*Numbering note (1.2.3): in 1.2.2 the ids W7 to W10 were given twice. The four 1.2.2 rows are now W12 to W15; the 1.2.0 rows keep W7 to W10 and W11 is unchanged.*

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
| W11 | 1.2.2 | 🟡 Limit | AI-written code that empties or rewrites a test with ordinary file calls passes the code screen. Found by the Hello World evaluation. | The write guard limits where the AI's own output files go, not what its code does when run (see S8). Freeze `tests/` and read the diff. |
| W12 | 1.2.2 | 🟡 Limit | The pre-commit check can be skipped with `git commit --no-verify`, and it only runs where someone installed it. | It is a reminder on your own machine, not a control. CI still decides. |
| W13 | 1.2.2 | 🟡 Limit | The run log is chained and flags a changed model, prompt or setting, but it is a local file. Someone who rewrites the whole file leaves no trace in it. | Fingerprint or freeze `logs/` with the rest of the project if the record matters. A cloud provider can also change a model behind the same name; the log records the name the service reported, nothing deeper. |
| W14 | 1.2.2 | 🟡 Limit | `wizard wisdom` finds sayings in the books by their layout (109 found). A saying printed in an unusual layout is not found. | The command quotes only text that is in the books, word for word; it does not show all of it. |
| W15 | 1.2.2 | 🟡 Limit | The advisory board is fixed rules sorted into six seats. No model and no person sits on it. | It asks the standard questions. It is not peer review. |
| W16 | 1.2.2 | 🟢 Fixed in 1.2.4 | `wizard hook --install` said "installed" when git was set to read hooks from another folder (`core.hooksPath`), so the check never ran. | Install now refuses and says why; status warns. |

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
| S16 | 1.2.1 | 🟢 Fixed in 1.2.2 | AI-written code could call the freeze through a renamed import (`import kp26kit as k; k.freeze(...)`) and pass the code screen. Found by the Hello World evaluation. | The screen now blocks any call to `freeze`, `write_sums` or `refreeze` as an attribute, whatever the name in front. Tested in `tests/test_v122.py`. |
| S17 | 1.2.0 | 🟢 Fixed in 1.2.4 | The scan of a finished package skipped files over 5 MB, so a key in a large file was not found, although SECURITY.md said the zip is scanned. | If you published a package with files over 5 MB, search them for keys. |
| S18 | 1.2.0 | 🟢 Fixed in 1.2.4 | A project's `slug` or `version` with `../` in it could put package files outside the package folder. | Only one plain folder name is accepted. |
