# 👋 Hello, KP26 World

Source: [`examples/hello-kp26-world/`](https://github.com/keyur140/kp26-method/tree/main/examples/hello-kp26-world)

The smallest complete KP26 project: one plan, one seed, one script, one report, one offline app, and an
evaluation that tries to break all of it. It needs only Python 3.10 or newer and never uses the network.

```bash
git clone https://github.com/keyur140/kp26-method
cd kp26-method
python examples/hello-kp26-world/hello.py       # 1. the study: all six habits, about a minute
python examples/hello-kp26-world/build_app.py   # 2. the offline app (PWA) built from its results
python examples/hello-kp26-world/break_it.py    # 3. the evaluation: 34 attacks, what is caught, what is missed
```

## 1. The study

You should see this, with exactly these numbers, on any machine:

```text
Hello, KP26 World!

[1 freeze ] MATCHES_FREEZE (Hello KP26 World v1, frozen on 2026-12-14)
[2 seed   ] master seed 20261214, sub-seed 'flips' = 604507713
[5 proof  ] a rigged coin was caught (90.3% heads) and a fair one passed (47.4%)
[4 numbers] 9 numbers in the report, each traced to results/facts.json
[3 hashes ] every file matches SHA256SUMS.txt: your run is byte-identical to the published one
[6 report ] 492 heads in 1,000 flips (49.2%): as expected.
```

The question is tiny on purpose: does a simulated coin land heads about half the time? The point is the six
habits around it.

| Habit | What the script did | File |
|---|---|---|
| 1. Freeze the plan first | Refused to start unless the plan, the script and the report template are exactly as frozen | [`PLAN.md`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/PLAN.md), [`freeze/FREEZE.json`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/freeze/FREEZE.json) |
| 2. One master seed | Took every random number from the master seed 20261214 through named sub-seeds | [`hello.py`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/hello.py) |
| 3. Fingerprint everything | Checked that your results have the same SHA-256 as the published ones | [`SHA256SUMS.txt`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/SHA256SUMS.txt) |
| 4. Code writes every number | Filled the report from the counted facts and traced each number back | [`results/report.md`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/results/report.md), [`results/facts.json`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/results/facts.json) |
| 5. Proof first | Ran the counting code on a rigged coin and a fair coin with known answers before the real flips | [`hello.py`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/hello.py) |
| 6. Report everything | Printed the result whether or not it matched the plan | [`results/report.md`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/results/report.md) |

## 2. The offline app (PWA)

`build_app.py` turns the result into an installable app in [`app/`](https://github.com/keyur140/kp26-method/tree/main/examples/hello-kp26-world/app): one page, no library, no outside
address. It writes the fingerprint of every app file into the service worker and into the release list
[`app/version.json`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/app/version.json), then checks the result the way an installed app would.

```bash
python -m http.server 8026 --bind 127.0.0.1 --directory examples/hello-kp26-world/app
# open http://127.0.0.1:8026 in Chrome or Edge, then use "Install" in the address bar
```

What the app does, and what was checked in a real browser (Chromium, 2026-12-14):

| Behaviour | Checked |
|---|---|
| Shows the result from `facts.json`; no number is typed into the page | yes |
| Works with the network switched off after the first visit | yes: reloaded offline, same result |
| "Check every file now": computes the SHA-256 of all 9 files in the browser and compares with the release list | yes: 9 of 9 match, online and offline |
| A changed update is refused: the new service worker fails its fingerprint check and the old version stays | yes: one file was changed on the server; the new worker ended as `redundant` and the page was unchanged |
| Nothing updates by itself: a good new version waits until you press the button | by design; not timed in a test |

<p align="center"><img src="https://raw.githubusercontent.com/keyur140/kp26-method/main/docs/img/hello-pwa.png" alt="The Hello, KP26 World app on a phone-sized screen, offline: the result, the six habits, the file check with 9 of 9 files matching, and the author's biography" width="320"/></p>

The browser checks were run by hand with a script, not in CI, because CI has no browser. The Python side of the
same rule (`check_release`) is tested in CI.

## 3. Break it: the evaluation

A hello-world that only runs proves that it runs. [`break_it.py`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/break_it.py) makes 34 controlled attacks on
throw-away copies of this project, plus one control where nothing is wrong, and records what each kp26kit check
said. The full table is in [`evaluation/EVALUATION.md`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/evaluation/EVALUATION.md)
([data](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/evaluation/results.json)).

| Area | Attacks | Detected | Missed by the check asked |
|---|---|---|---|
| Freeze (plan, code, lock file, seed) | 11 | 8 | 3 |
| Numbers (report, trace, facts) | 6 | 5 | 1 |
| Offline app (release list) | 5 | 4 | 1 |
| Guards (future data, two seeds, blinding) | 3 | 3 | 0 |
| Wizard (what AI output may write or run) | 9 | 8 | 1 |
| **Total** | **34** | **28** | **6** |

The six misses are the honest part. Each is a case where one local check cannot be enough, and the evaluation
file says what closes it: a rebuilt lock file is caught by the root written outside the project and by a rerun;
a forged facts file is caught by the fingerprints and by a rerun; a rebuilt release list needs a signature,
which this example does not have. Writing this evaluation also found one real gap in kp26kit (AI-written code
could call the freeze through an alias), which is fixed in 1.2.2 and now has a test.

You can also break it by hand. Undo each change with `git checkout examples/hello-kp26-world`.

1. Change one word in `PLAN.md`. `hello.py` stops at habit 1: `DEVIATION_FROM_FREEZE: CHANGED  PLAN.md`.
2. Change `N_FLIPS` in `hello.py`. It stops at habit 1 again, because the script is frozen too.
3. Edit a fingerprint in `SHA256SUMS.txt`. It stops at habit 3: your run no longer matches the published one.

## Who made it

[`AUTHOR.md`](https://github.com/keyur140/kp26-method/blob/main/examples/hello-kp26-world/AUTHOR.md): a short biography of Keyur Shaileshkumar Patel, with every fact tied to a public record.
The same text is in the app.

## Make it yours

Copy the folder, write your own question in `PLAN.md`, change `hello.py`, then freeze and fingerprint again:

```bash
python -m kp26kit freeze freeze/FREEZE.json PLAN.md hello.py report_template.md \
    --label "my first study v1" --date 2026-12-14 --master-seed 20261214 --root .
python hello.py            # stops at habit 3 the first time: there is no published run to compare with yet
python -m kp26kit sums .   # inside a git repository: fingerprints every tracked file
```

For a full project with a plan template, a study file, tests and publishing steps, use the Wizard:
`python -m kp26kit wizard init`.

## Honest limits

This example shows the habits and tests the checks. It is not a finding, and it is not a comparison with other
tools. A coin flip in software is fair by construction. Byte-identical results rely on Python's `random` module
giving the same stream for the same seed, which it does for `random.Random(seed).random()` on the Python
versions this repository tests (3.10, 3.12 and 3.13). The app is not signed. The attacks were chosen by the
author and an AI assistant, not by an outside reviewer.
