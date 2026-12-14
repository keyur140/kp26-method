# 👋 Hello, KP26 World

Source: [`examples/hello-kp26-world/`](https://github.com/keyur140/kp26-method/tree/main/examples/hello-kp26-world)

The smallest complete KP26 project: one plan, one seed, one script, one report. It takes about a minute, needs
only Python 3.10 or newer, and never uses the network.

```bash
git clone https://github.com/keyur140/kp26-method
cd kp26-method
python examples/hello-kp26-world/hello.py
```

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

## What just happened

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

## Now break it

Each of these should make the script stop and say why. Undo each change with `git checkout examples/hello-kp26-world`.

1. Change one word in `PLAN.md`. The script stops at habit 1: `DEVIATION_FROM_FREEZE: CHANGED  PLAN.md`.
2. Change `N_FLIPS` in `hello.py`. It stops at habit 1 again, because the script is frozen too.
3. Edit a fingerprint in `SHA256SUMS.txt`. It stops at habit 3: your run no longer matches the published one.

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

This example shows the habits, not a finding. A coin flip in software is fair by construction. Byte-identical
results rely on Python's `random` module giving the same stream for the same seed, which it does for
`random.Random(seed).random()` on the Python versions this repository tests (3.10, 3.12 and 3.13).
