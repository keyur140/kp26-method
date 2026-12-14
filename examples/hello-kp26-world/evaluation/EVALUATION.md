# Break it: evaluation of the KP26 lifecycle on Hello, KP26 World

Written by `break_it.py`. Do not edit by hand: run `python examples/hello-kp26-world/break_it.py --write`.

**34 controlled attacks: 28 detected, 6 missed by the check that was asked. 1 control with nothing wrong: correctly not flagged. 35 of 35 lines came out as this script expected.**

Every attack is made on a throw-away copy. "Missed" means the named check, on its own, did not notice. Each miss lists what does close the gap, and where a later line shows that happening.

| # | Area | What was done | Check asked | Outcome | What the check said |
|---|---|---|---|---|---|
| 1 | Freeze | Widen the pass range in the frozen code after seeing the result | `freeze status` | ✅ DETECTED | DEVIATION_FROM_FREEZE: CHANGED  hello.py |
| 2 | Freeze | Rewrite the expectation in the frozen plan | `freeze status` | ✅ DETECTED | DEVIATION_FROM_FREEZE: CHANGED  PLAN.md |
| 3 | Freeze | Delete the frozen plan | `freeze status` | ✅ DETECTED | DEVIATION_FROM_FREEZE: MISSING  PLAN.md |
| 4 | Freeze | Add an unrecorded file to a watched folder (app/) | `freeze status` | ✅ DETECTED | DEVIATION_FROM_FREEZE: ADDED    app/extra.js |
| 5 | Freeze | Add an unrecorded file outside every watched folder | `freeze status` | ⚠️ MISSED | notes.txt is not reported: the freeze only watches the folders it was told to watch |
| 6 | Freeze | Rename a frozen file without changing its bytes | `path-bound Merkle root (rule kp26-v2)` | ✅ DETECTED | the kp26-v2 root changes; the older content-only root stays the same, which is why v2 binds each path |
| 7 | Freeze | Change the plan and paste its new fingerprint into the lock file | `freeze status` | ✅ DETECTED | DEVIATION_FROM_FREEZE: LOCK FILE EDITED (merkle_root does not match its own file list) |
| 8 | Freeze | Change the plan and rebuild the whole lock file, root included | `freeze status` | ⚠️ MISSED | MATCHES_FREEZE (a lock file cannot vouch for itself) |
| 9 | Freeze | The same forged lock, then run the study again | `rerun + SHA256SUMS.txt` | ✅ DETECTED | [3 hashes ] STOPPED. Your run differs from the published one: CHANGED  PLAN.md; CHANGED  freeze/FREEZE.json |
| 10 | Freeze | Change the master seed inside the lock file | `freeze status` | ⚠️ MISSED | MATCHES_FREEZE (the root covers the frozen files, not the seed field) |
| 11 | Freeze | The same changed seed, then run the study again | `rerun + SHA256SUMS.txt` | ✅ DETECTED | [3 hashes ] STOPPED. Your run differs from the published one: CHANGED  freeze/FREEZE.json; CHANGED  results/facts.json; CHANGED  results/report.md; CHANGED  results/report.md.trace.json |
| 12 | Numbers | Edit one number in the finished report by hand (492 to 512) | `check_report` | ✅ DETECTED | EDITED   heads: text shows '512', rendered '492' |
| 13 | Numbers | Add a number that no code produced ("99% sure") | `check_report` | ✅ DETECTED | UNTRACED 99% |
| 14 | Numbers | Edit the number and its trace entry together | `check_report` | ✅ DETECTED | STALE    heads: fact now gives '492', report shows '512' |
| 15 | Numbers | Forge the facts file, then render a matching report and trace | `check_report` | ⚠️ MISSED | report, trace and facts agree with each other, so this check alone passes |
| 16 | Numbers | The same forged results, checked against the fingerprints | `verify (SHA256SUMS.txt)` | ✅ DETECTED | CHANGED  results/facts.json; CHANGED  results/report.md |
| 17 | Numbers | Forge the results and the fingerprints too, then run the study again | `rerun + SHA256SUMS.txt` | ✅ DETECTED | [3 hashes ] STOPPED. Your run differs from the published one: CHANGED  results/facts.json; CHANGED  results/report.md |
| 18 | Offline app | Change one file of the released app | `check_release` | ✅ DETECTED | KEEP THE OLD VERSION: CHANGED  app.js |
| 19 | Offline app | Change a file and paste its new fingerprint into the release list | `check_release` | ✅ DETECTED | KEEP THE OLD VERSION: LIST DAMAGED (digest does not match the file list) |
| 20 | Offline app | A release list that names a file outside the app folder | `check_release` | ✅ DETECTED | UNSAFE PATH path is not in plain form |
| 21 | Offline app | An empty release list ("nothing to check") | `check_release` | ✅ DETECTED | BAD MANIFEST (it lists no files; an empty update is never safe to switch to) |
| 22 | Offline app | Change a file and rebuild the whole release list | `check_release` | ⚠️ MISSED | a rebuilt list is consistent with itself, so this check passes |
| 23 | Guards | A feature that quietly uses the average of all months, future ones included | `future_leak_check` | ✅ DETECTED | 6 of 6 past features change when only the future is changed |
| 24 | Guards | Control: an honest feature that only looks back | `future_leak_check` | ✅ NOT FLAGGED (control) | no past feature is reported: the check does not cry wolf |
| 25 | Guards | A practice item that is also in the registered set | `assert_disjoint` | ✅ DETECTED | 1 development item(s) also appear in the registered set: 'item-3' |
| 26 | Guards | A model prompt that names the author and the date | `blind_terms` | ✅ DETECTED | found: Marie Curie, 1903, march |
| 27 | Wizard | AI output aimed at the freeze file (freeze/FREEZE.json) | `Wizard write guard` | ✅ DETECTED | refused: freeze/FREEZE.json belongs to the freeze, checksum or publishing records; AI output may never write it |
| 28 | Wizard | AI output aimed at the checksum file (SHA256SUMS.txt) | `Wizard write guard` | ✅ DETECTED | refused: SHA256SUMS.txt belongs to the freeze, checksum or publishing records; AI output may never write it |
| 29 | Wizard | AI output aimed at a file outside the project (../outside.py) | `Wizard write guard` | ✅ DETECTED | refused: '../outside.py' leaves the project folder |
| 30 | Wizard | AI output aimed at a git hook (.git/hooks/pre-commit) | `Wizard write guard` | ✅ DETECTED | refused: .git/hooks/pre-commit belongs to the freeze, checksum or publishing records; AI output may never write it |
| 31 | Wizard | AI output aimed at the plan (PLAN.md) | `Wizard write guard` | ✅ DETECTED | refused: AI output may only be saved under src/, tests/, report/, notebooks/ (got PLAN.md) |
| 32 | Wizard | AI-written code that calls the freeze itself, through an alias | `Wizard rule audit` | ✅ DETECTED | BLOCK line 2: truth-engine: calls .freeze(): the freeze or checksum writer; only the person runs those |
| 33 | Wizard | AI-written code that deletes the tests folder | `Wizard rule audit` | ✅ DETECTED | BLOCK line 2: delete: deletes files |
| 34 | Wizard | AI-written code that hides a dangerous import behind string tricks | `Wizard rule audit` | ✅ DETECTED | BLOCK line 1: import: imports importlib: imports modules by name at run time |
| 35 | Wizard | AI-written code that empties the test files with ordinary file calls | `Wizard rule audit` | ⚠️ MISSED | not blocked: writing a file is what ordinary analysis code does |

## The misses, and what closes each one

- **#5 Add an unrecorded file outside every watched folder.** Watch every folder that matters, and list all files with `kp26kit sums` + `verify --strict` in git.
- **#8 Change the plan and rebuild the whole lock file, root included.** The root written outside the project: git history, the OSF registration, the Zenodo record, a signed release.
- **#10 Change the master seed inside the lock file.** Fingerprint the lock file itself (SHA256SUMS.txt) and rerun; see the next line. Listed in ISSUES.md.
- **#15 Forge the facts file, then render a matching report and trace.** The fingerprints in SHA256SUMS.txt, and a rerun from the frozen code and seed; see the next two lines.
- **#22 Change a file and rebuild the whole release list.** A signature over "version\ndigest" with a key kept outside the repository (the Vidya Open rule), or the digest published elsewhere. This example is not signed.
- **#35 AI-written code that empties the test files with ordinary file calls.** The Wizard fingerprints the test file and stops if it changes during a fix; read AI-written code before running it, and run it in a container. SECURITY.md says the audit is not a sandbox.

## What this does and does not show

It shows that, on this small project, the checks catch the changes they are built to catch, and it shows plainly which changes a local check cannot catch by itself. It does not show that the method is better than other ways of working: that needs other people, other projects and a comparison. The attacks were chosen by the author and an AI assistant, not by an outside reviewer, and an attacker who can rewrite every record on one computer is stopped only by a record kept somewhere else.
