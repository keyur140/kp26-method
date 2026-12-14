# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Hello, KP26 World: the six habits of the KP26 Method in one small script.

    python examples/hello-kp26-world/hello.py

It needs Python 3.10 or newer and nothing else. It never uses the network and writes only into this folder's
results/ directory. On every machine it must produce the same bytes, which the last step checks.
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
try:
    import kp26kit
except ImportError:                                   # not installed: use the copy in this repository
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    import kp26kit

LOCK = "freeze/FREEZE.json"
N_FLIPS, LOW, HIGH = 1000, 0.45, 0.55


def flip(seed: int, n: int, p_heads: float = 0.5) -> int:
    """Flip a coin n times with its own random stream and return the number of heads."""
    rng = random.Random(seed)
    return sum(rng.random() < p_heads for _ in range(n))


def as_expected(share: float) -> bool:
    return LOW <= share <= HIGH


def say(habit: str, text: str) -> None:
    print(f"[{habit}] {text}")


def main(root: Path = HERE) -> int:
    print("Hello, KP26 World!\n")

    # Habit 1. Freeze the plan first: the plan, this script and the report template must be as frozen.
    try:
        kp26kit.require_freeze(root, LOCK)
    except kp26kit.FreezeBroken as e:
        say("1 freeze ", f"STOPPED. {e}")
        return 1
    lock = json.loads((root / LOCK).read_text(encoding="utf-8"))
    say("1 freeze ", f"MATCHES_FREEZE ({lock['label']}, frozen on {lock['frozen_on']})")

    # Habit 2. One master seed: every random stream is a named sub-seed of it.
    master = lock["master_seed"]
    seeds = {name: kp26kit.sub_seed(master, name) for name in ("flips", "proof-fair", "proof-rigged")}
    kp26kit.assert_disjoint([seeds["proof-fair"], seeds["proof-rigged"]], [seeds["flips"]])
    say("2 seed   ", f"master seed {master}, sub-seed 'flips' = {seeds['flips']}")

    # Habit 5 comes before the real run. Proof first: the counting code must get two known answers right.
    fair = flip(seeds["proof-fair"], N_FLIPS) / N_FLIPS
    rigged = flip(seeds["proof-rigged"], N_FLIPS, p_heads=0.9) / N_FLIPS
    if not as_expected(fair) or as_expected(rigged):
        say("5 proof  ", f"STOPPED. Known answers not found (fair {fair:.3f}, rigged {rigged:.3f}).")
        return 1
    say("5 proof  ", f"a rigged coin was caught ({rigged:.1%} heads) and a fair one passed ({fair:.1%})")

    # The real run.
    heads = flip(seeds["flips"], N_FLIPS)
    share = heads / N_FLIPS
    ok = as_expected(share)

    # Habit 4. Code writes every number: facts go to a file, and the report is filled in from that file.
    facts = {"master_seed": master, "flips_seed": seeds["flips"], "n_flips": N_FLIPS, "heads": heads,
             "share": share, "low": LOW, "high": HIGH, "fair_share": fair, "rigged_share": rigged}
    out = root / "results"
    out.mkdir(exist_ok=True)
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    template = (root / "report_template.md").read_text(encoding="utf-8")
    template = template.replace("{{verdict_text}}", "as expected" if ok else "NOT as expected")
    text, trace = kp26kit.render(template, facts)
    (out / "report.md").write_text(text, encoding="utf-8", newline="\n")
    (out / "report.md.trace.json").write_text(json.dumps(trace, indent=1) + "\n", encoding="utf-8", newline="\n")
    problems = kp26kit.check_report(text, trace, facts)
    if problems:
        say("4 numbers", "STOPPED. " + "; ".join(problems))
        return 1
    say("4 numbers", f"{len(trace)} numbers in the report, each traced to results/facts.json")

    # Habit 3. Fingerprint everything: your files must have the same SHA-256 as the published ones.
    if not (root / "SHA256SUMS.txt").is_file():
        say("3 hashes ", "STOPPED. SHA256SUMS.txt is missing, so there is nothing to compare your run with.")
        return 1
    problems = kp26kit.verify_sums(root)
    if problems:
        say("3 hashes ", "STOPPED. Your run differs from the published one: " + "; ".join(problems))
        return 1
    say("3 hashes ", "every file matches SHA256SUMS.txt: your run is byte-identical to the published one")

    # Habit 6. Report everything: the result is printed whether or not it is what the plan expected.
    say("6 report ", f"{heads} heads in {N_FLIPS:,} flips ({share:.1%}): "
                     + ("as expected." if ok else "NOT as expected, and reported anyway."))
    print("\nRead results/report.md. Then change one word in PLAN.md and run this again.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
