# The KP26 Method in short

The KP26 Method is a way of doing AI and computer-based research so that anyone can check every claim, not
just trust it. It rests on six habits, done in code every time so the checks cannot be skipped. The method
makes claims checkable, not true: fingerprints prove sameness, not correctness.

## Habit 1: write the plan down and freeze it first

Before the real (confirmatory) data is opened, write the plan: the question, what you expect, what is measured,
the test, and what counts as support. Register it publicly (OSF gives a DOI and a timestamp). In code, the plan is
frozen: a lock file stores the SHA-256 fingerprint of the plan, the settings and the code. Before a confirmatory
run the software compares every file with the lock. If everything matches it prints MATCHES_FREEZE and runs. If
anything changed it prints DEVIATION_FROM_FREEZE, lists the files, and refuses to start. Files added later under a
watched folder are reported as ADDED. A lock file cannot vouch for itself: its Merkle root must also be written
somewhere the author cannot change later, such as the OSF registration or the Zenodo record.
Commands: `python -m kp26kit wizard lock`, `python -m kp26kit status freeze/FREEZE.json`.

## Habit 2: one master seed for all randomness

Every random choice comes from one fixed number, the master seed, which is the freeze date written as YYYYMMDD.
Every other seed is derived from it with `kp26kit.sub_seed(master, "stream name")`. Development and practice data
use a separate seed and must never equal registered data (the two-seed rule). Runs save the seeds they used.
A seed makes the derivation repeatable; a different library version or machine can still give different numbers,
so versions are pinned and reruns on other machines are evidence to collect.

## Habit 3: fingerprint everything

Every file gets a SHA-256 fingerprint, listed in one checksum file (`SHA256SUMS.txt`). Anyone can check them with
`sha256sum -c SHA256SUMS.txt` or `python -m kp26kit verify . --strict`. All fingerprints combine into one Merkle
root, a single code that changes if any file changes, is renamed or is added. Each release is archived (Zenodo)
with its own DOI, and the package fingerprint is written in the registration.

## Habit 4: code writes every number

No result is typed by hand. Reports are templates in which each number is a named placeholder such as
`{{accuracy:.1%}}`; code fills them from the run's output and keeps a trace. A later check confirms no number was
edited, none is stale and none lacks a source. A number checker is a screen, not a proof: it cannot tell if a
correct value from the wrong metric was used. An AI model may turn computed numbers into sentences, but any
sentence with a number the code did not compute is rejected.
Commands: `python -m kp26kit render TEMPLATE FACTS OUT`, `python -m kp26kit check-report OUT FACTS`.

## Habit 5: prove the machine works before trusting it

A pipeline must first find a known, planted answer (known-answer check), and must find nothing when nothing is
there (null or placebo check). Only then do its real results count. Tests run automatically on every change.
Exploratory or pilot output is labelled EXPLORATORY and never mixed with confirmatory results.

## Habit 6: report everything, including what failed

Three logs are always public. `DECISIONS.md` records each design choice and why. `DEVIATIONS.md` records every
change from the registered plan. `ISSUES.md` records known problems. Null and negative results are reported in
the same place and size as positive ones. A change to a frozen plan is never silent: it is a deviation, or a new
version with a new freeze.

## The three levels

Any project can adopt the method in three levels. Checkable: fingerprints, one seed, tests. Honest: code writes
the numbers, proof first, the three logs. Registered: the plan is frozen and publicly registered before the
confirmatory data is opened. Start with Checkable; it costs an afternoon.

## Honest limits

The method does not make a study correct, important or ethical. It does not replace peer review, ethics review
or domain knowledge. No KP26 study has yet been rerun end to end by someone outside the lab; outside replication
is the top priority.
