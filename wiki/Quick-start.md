# Quick start

Want to see it work before reading anything? Run [[Hello KP26 World]] first: one command, about a minute.

```bash
pip install "git+https://github.com/keyur140/kp26-method"   # kp26kit: Python 3.10+, no other dependencies
```

**1. Pick the master seed** (the freeze date) and derive every other seed from it:

```bash
python -m kp26kit seed 2026-12-11 data        # one named sub-seed of master seed 20261211
```

**2. Write the plan, then freeze it:**

```bash
python -m kp26kit freeze freeze/FREEZE.json PLAN.md config.yaml --label "my study v1" --date 2026-12-11 --master-seed 20261211
python -m kp26kit status freeze/FREEZE.json   # MATCHES_FREEZE, or the list of what changed
```

**3. Guard the confirmatory run and the report in code:**

```python
from kp26kit import require_freeze, number_check, assert_disjoint

require_freeze(".", "freeze/FREEZE.json")              # refuses to run if the plan changed
assert_disjoint(dev_items, registered_items)           # the two-seed rule
bad = number_check(report_text, computed_values, allowed=["2026"])
assert not bad, f"numbers not computed by code: {bad}"
```

**4. Fingerprint every file and check it in CI:**

```bash
python -m kp26kit sums .                      # SHA256SUMS.txt in sha256sum format
python -m kp26kit verify . --strict           # VERIFIED, or what is missing, changed or unlisted
```

Then score the project with the [20-item checklist](https://github.com/keyur140/kp26-method/blob/main/CHECKLIST.md).
