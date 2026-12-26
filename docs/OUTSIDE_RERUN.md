# 🔁 Rerun it yourself: the one-page outside check

*Licence: CC BY-NC-ND 4.0, or a commercial licence. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent), ORCID 0009-0008-5261-043X.*

**Why this page exists.** The biggest open item of the KP26 Method is that nobody outside the lab has rerun a
KP26 study end to end ([ISSUES.md](../ISSUES.md), M1). This page is the whole procedure for doing that with the
smallest study in the repository. It takes about ten minutes. A failed rerun is as useful as a passed one:
please report either.

**What you need.** Any computer with Python 3.10 or newer and git. Nothing is installed, and after the download
nothing uses the network. You do not need an account, a key or the author's help. Please do not ask the author
for help before you report: the point is that the files alone are enough.

## The steps

```bash
# 1. Get the released version (a fixed tag, not the moving main branch)
git clone --branch v1.2.6 --depth 1 https://github.com/keyur140/kp26-method
cd kp26-method

# 2. Check that the files are the released files
python -m kp26kit verify . --strict            # needs: export PYTHONPATH=$PWD/src   (Windows: set PYTHONPATH=%cd%\src)
python -m kp26kit status freeze/FREEZE.json

# 3. Rerun the study, the app build and the attack evaluation
python examples/hello-kp26-world/hello.py
python examples/hello-kp26-world/build_app.py
python examples/hello-kp26-world/break_it.py

# 4. Optional: the full test suite (needs: pip install pytest)
python -m pytest -q
```

## What you should see

| Step | Pass looks like | A real failure looks like |
|---|---|---|
| 2 `verify` | `VERIFIED` | Any line naming a file as changed, missing or added |
| 2 `status` | `MATCHES_FREEZE` | `CHANGED` with a list |
| 3 `hello.py` | Six numbered lines, among them `your run is byte-identical to the published one` and `492 heads in 1,000 flips (49.2%): as expected.` | Different numbers, or a message naming a file that differs |
| 3 `build_app.py` | `SAFE TO SWITCH: every file matches the release list.` | `KEEP THE OLD VERSION` and the reason |
| 3 `break_it.py` | `34 controlled attacks: 28 detected, 6 missed by the check that was asked` and `35 of 35 lines came out as this script expected` | Any other count |
| 4 tests | All pass | Any failure |

One more check that does not depend on the files you just downloaded: the Merkle root printed in
`freeze/FREEZE.json` of v1.2.6 should be
`0684c7bc5e0f98797a7807b5ead0d3b1f7553d1dba11162df1cfcf236e6a5364`. Read that number on the `main` branch on GitHub, not
in your own copy. A lock file cannot vouch for itself (ISSUES.md, M3). For a check against an archive that nobody can
change, rerun v1.2.3 instead: its root is in the Zenodo record 10.5281/zenodo.25331502.

## What to report

Open an issue at <https://github.com/keyur140/kp26-method/issues> with the title "Outside rerun" and:

1. Your operating system and its version, your processor type (for example x86-64 or ARM), and the output of
   `python --version`.
2. The commit you ran: the output of `git rev-parse HEAD`.
3. For each step above: pass or fail, and for a failure the full text that was printed.
4. Whether you needed anything that this page did not tell you.
5. How you would like to be named in the record, or that you prefer not to be named.

## What a rerun shows, and what it does not

- **It shows** that a person with no tie to the lab got byte-identical results from the published files on
  their own machine, and that the checks reported what they are documented to report.
- **It does not show** that the method works on a real study, that the 34 attacks cover what a real attacker
  would try, or that any KP26 research finding is true. Those need reruns of the full study repositories and
  independent review.
- Every reported rerun, passed or failed, will be listed in ISSUES.md under M1 with the reporter's consent.
