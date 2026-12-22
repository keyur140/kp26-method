# 🛡️ Security

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.*

## Reporting a problem

Please report a vulnerability privately to [kp26.research.lab@gmail.com](mailto:kp26.research.lab@gmail.com)
or through GitHub's "Report a vulnerability" button on this repository. Please do not open a public issue for it.
You will get a reply within 14 days. Supported version: the latest release. Confirmed problems are listed in
[`ISSUES.md`](ISSUES.md) with the version that fixed them, and credited to the reporter if they wish.

## What KP26 is, and is not

kp26kit gives a project integrity, reproducibility and evidence that can be checked: a frozen plan, derived
seeds, fingerprints, numbers written by code. It is **not** a sandbox, an operating-system security boundary,
a proof that a study is right, or a complete defence against hostile code. A matching hash proves sameness,
not truth. A static check of code is not safe execution.

No outside security firm has tested this code. Version 1.2.1 answers a source-code review; an independent
review of these fixes is wanted and is listed as open in `ISSUES.md` (S9).

## Trusted and untrusted

| Trusted | Untrusted: treated as hostile data |
|---|---|
| The installed kp26kit core, Python and the operating system | AI-written code and text |
| Your own settings file, `~/.kp26kit/wizard_config.json` | A project's `wizard_config.json` (it can come from anyone) |
| The freeze or release record held **outside** the project (OSF, Zenodo, a signed attestation) | Lock files, checksum files, release and precache manifests, report traces |
| What you type and confirm at the keyboard | File names from any list or command line; downloaded projects, their `knowledge/` folder and data |
| | Answers from AI services and from GitHub, OSF and Zenodo |

## What the code must do (each line has a test in `tests/test_security.py`)

| # | Rule | Where |
|---|---|---|
| 1 | A project's settings can never choose where an API key is sent, which environment variable it is read from, the key itself, or the address of the "local" model. | `wizard/config.py` |
| 2 | A project's settings can switch redaction on, never off. | `wizard/config.py` |
| 3 | The address is shown before every call that leaves the computer, with a preview of the redacted text. A non-official address is flagged. | `wizard/build.py` |
| 4 | No confirmation, no call. A library call with no way to ask sends nothing. | `wizard/build.py` |
| 5 | Requests carrying a key or token never follow a redirect, and never go to plain `http://`. Upload tokens go only to the service's own address. | `wizard/llm.py`, `wizard/publish.py` |
| 6 | Every file name from a list is a plain relative path inside the project: no `..`, no absolute path, no backslash, no link that leads out. The same holds for the lock and checksum files it writes. On Windows, device names, `:` and a trailing dot or space are refused too. | `paths.py`, used by `freeze`, `hashing`, `web`, `wizard` |
| 7 | A release manifest that is malformed, empty, or names a file outside the app is never "safe to switch". | `web.py` |
| 8 | A lock with an unknown version or Merkle rule, no files, or a bad digest is a deviation, never a match. An unknown rule is never read as an older one. | `freeze.py` |
| 9 | A damaged checksum file is a failure, never "verified". Merkle functions accept only real SHA-256 digests. | `hashing.py` |
| 10 | A package holds real files only. Symbolic links are refused. Secret files are left out at any depth, and every file of the finished zip, whatever its size, is scanned for keys. The package folder must be one plain name. | `hashing.py`, `wizard/publish.py`, `tools/package.py` |
| 11 | AI output is saved only through the write guard, never to freeze, checksum, CI or settings files. | `wizard/guard.py` |
| 12 | AI-written code is screened line by line and as a syntax tree (renamed imports, `getattr` tricks, `importlib`, `ctypes`, `pickle`). Code that does not parse is refused. | `wizard/guard.py` |
| 13 | Tests of AI-written code run without the person's keys and tokens in the environment, with a time limit. | `wizard/build.py` |
| 14 | The leak guard reports past features that change, appear or vanish, and gives the feature builder copies of the data. | `guards.py` |
| 15 | Seed stream names cannot be ambiguous (no `:` inside a name). Seeds from earlier versions do not change. | `seeds.py` |
| 16 | Scientific notation is read as one number, and `.5` is read as a number. | `numcheck.py` |
| 17 | A report trace must be well formed: whole-number spans inside the text, no overlaps. A fact is a number, or text with no digit in it, and only plain number formats are accepted. | `report.py` |
| 18 | AI-written code that calls the freeze or checksum writer is blocked, also when the call goes through a module or an alias (`k.freeze(...)`). Found by the break-it evaluation; fixed in 1.2.2. | `wizard/guard.py` |
| 19 | The pre-commit hook is written only on request, only inside a real `.git` folder, never through a link, and never over a hook kp26kit did not write. If git reads hooks from another folder (`core.hooksPath`), nothing is written and the status says so. The Python path written into it may not contain shell characters. | `wizard/hook.py` |
| 20 | Each line of the AI log holds the SHA-256 of the line before it; `wizard runs` reports a broken chain and a saved prompt or answer whose fingerprint changed. | `wizard/runlog.py` |

## Known limits

- **Running AI-written code is not isolated.** The clean environment removes keys from the child process; the code
  can still read your files and use the network. Run unread code in a container or a virtual machine with no network.
- **The code screen can be beaten** by someone who tries. It is an early filter, not a boundary.
- **Path checks are made at one moment.** A program that swaps a file for a link between the check and the read
  (a race) is not stopped. Do not run kp26kit on a folder that an untrusted program is rewriting.
- **Redaction is a pattern screen.** Names, addresses and stories are not caught. The preview shows what will be sent.
- **A project's `knowledge/` folder and PLAN.md go into prompts.** A hostile project can try to steer the model
  with text there (prompt injection). The write guard, the code screen and your reading of the code are the defence.
- **A lock, a manifest and a trace cannot vouch for themselves.** Whoever can change the files can rewrite them.
  The Merkle root or digest must be compared with a record outside the project, and manifests should be signed.
- **The master seed in a lock file is not covered by the Merkle root.** Changing it leaves `status` at MATCHES_FREEZE.
  It is caught by the fingerprint of the lock file in `SHA256SUMS.txt` and by a rerun (ISSUES.md K5).
- **A git hook can be skipped** with `git commit --no-verify`. The commit check is a reminder, not a lock.
- **The Hello World app is not signed.** Its release list can be rebuilt by whoever can change the files.
- **A build attestation proves where a package was built**, not that the code is correct or a study valid.
