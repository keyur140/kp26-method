# kp26kit

**A small Python toolkit that makes a study checkable by anyone: lock the plan before the data, take all randomness from one seed, fingerprint every file, and let code write every number.**

It is the reference toolkit of the [KP26 Method](https://github.com/keyur140/kp26-method), which is registered on OSF ([osf.io/xte3m](https://osf.io/xte3m/)). It needs Python 3.10 or newer and no other package.

```bash
pip install kp26kit
```

## Try it in a minute

```bash
echo "Prediction: the coin is fair. Stop after 1,000 flips." > PLAN.md
python -m kp26kit freeze freeze/FREEZE.json PLAN.md --label "coin study" --date 2026-12-26
python -m kp26kit status freeze/FREEZE.json   # MATCHES_FREEZE
python -m kp26kit seed 2026-12-26 flips       # 1732926988, the same on every computer
python -m kp26kit sums .                      # wrote SHA256SUMS.txt
python -m kp26kit verify . --strict           # VERIFIED
```

Now change one word in `PLAN.md` and ask for the `status` again. It prints `CHANGED  PLAN.md` and `DEVIATION_FROM_FREEZE`, and ends with exit code 1, so an automatic check fails.

The same seed in Python:

```python
import random
from kp26kit import master_seed_from_date, sub_seed

rng = random.Random(sub_seed(master_seed_from_date("2026-12-26"), "flips"))
print(sum(rng.random() < 0.5 for _ in range(1000)))   # 481
```

## What is in it

| For | Commands (`python -m kp26kit ...`) | What they do |
|---|---|---|
| Freezing the plan | `freeze`, `status` | Lock files before the data, and later show every changed or added file |
| One master seed | `seed` | Make a separate seed for each purpose from one date |
| Fingerprints | `sums`, `verify`, `merkle` | Write and check a list that `sha256sum` can read too, and one root for all of it |
| Numbers in a report | `render`, `check-report`, `numcheck` | Fill a report from saved results, and find numbers that do not come from them |
| Apps that work offline | `release`, `check-release`, `precache`, `sri` | Check an update before switching to it |
| A guided set-up, if you want one | `wizard` | Set up, check and publish a project. It also works without any AI |

`python -m kp26kit --help` lists every option.

## What it does not do

It makes claims checkable, not true: a frozen, verified study can still be wrong. A lock file cannot vouch for itself, so compare its Merkle root with a copy that was published somewhere else. Nobody outside the lab has yet rerun a KP26 study from start to end. Every known problem is in the [issue list](https://github.com/keyur140/kp26-method/blob/main/ISSUES.md).

## Read more

- [The method](https://github.com/keyur140/kp26-method/blob/main/METHOD.md), [how to use it for any project](https://github.com/keyur140/kp26-method/blob/main/ANY_PROJECT.md), the [checklist](https://github.com/keyur140/kp26-method/blob/main/CHECKLIST.md) and the [seed standard](https://github.com/keyur140/kp26-method/blob/main/SEED_STANDARD.md)
- [The smallest complete example](https://github.com/keyur140/kp26-method/tree/main/examples/hello-kp26-world), with an offline app and a script that attacks the whole project
- [Rerun it yourself](https://github.com/keyur140/kp26-method/blob/main/docs/OUTSIDE_RERUN.md), [the Wizard](https://github.com/keyur140/kp26-method/blob/main/docs/WIZARD.md), [security](https://github.com/keyur140/kp26-method/blob/main/SECURITY.md), [changelog](https://github.com/keyur140/kp26-method/blob/main/CHANGELOG.md) and [wiki](https://github.com/keyur140/kp26-method/wiki)

## Author, licence and citation

**KEYUR SHAILESHKUMAR PATEL**, ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X). (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK. (2) Independent researcher, KP26 Research Lab. *Conducted independently; not an official Brunel University London project.*

The code is under AGPL-3.0-only, or a paid [commercial licence](https://github.com/keyur140/kp26-method/blob/main/COMMERCIAL.md). The documents, and the author's books inside the package, are under [CC BY-NC-ND 4.0](https://github.com/keyur140/kp26-method/blob/main/LICENSE-DOCS.md), or the same commercial licence. To cite it, use [CITATION.cff](https://github.com/keyur140/kp26-method/blob/main/CITATION.cff) or the [latest archived release on Zenodo](https://zenodo.org/badge/latestdoi/1492753373).

An AI assistant, Claude (by Anthropic), helped to write and test the code and the documents under the author's direction.
