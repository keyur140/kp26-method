# The 20 checks in short

Each check is yes, no or not applicable, and each yes must point to a file, a command or a link that anyone can
open. A claim without a pointer counts as no. Report the score with its pointers, never alone.

## Freeze checks

The plan is written before confirmatory data is opened. A lock file stores fingerprints of plan, config and code,
covers whole folders, and its root is also recorded outside the repository. A status command prints MATCHES_FREEZE
or lists what changed. The confirmatory command refuses to start if the freeze is broken. The plan is registered
publicly with a timestamp.

## Seed checks

One master seed, written in the config and the registration. Every other seed is derived by a written rule.
Development data uses a separate seed with a no-overlap self-check. Runs save the seeds they used.

## Fingerprint checks

Every tracked file is listed in one checksum file. CI fails if a checksum is wrong. Each run writes a manifest
(config fingerprint, seeds, versions, hardware). Each release is archived with its own DOI.

## Number checks

Every number in reports, tables and figures is produced by code from run outputs. Every number is traced to a
named output, or at least screened by a number checker.

## Proof checks

A known-answer or planted-effect check passes before real results count. A null or placebo check finds nothing
when nothing is there. Automated tests run on every change.

## Reporting checks

DECISIONS, DEVIATIONS and ISSUES logs are public. Unsupported or failed results are reported as prominently as
supported ones.
