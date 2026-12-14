# Practices from three KP26 projects in development

These are taken from section 7 of METHOD.md. The three projects are still in development and their repositories
are not public yet.

## MEWS: migration early-warning and scenario system

Future-data guard: at the start of every run, every value after a cut-off month is multiplied by 50, and the run
stops if any feature at or before that month changes. A leak would make any method look brilliant.
In kp26kit: `future_leak_check`.

Name-blinding guard: a prompt to an AI model may not contain any country name, country code, route name, year or
month name, so the model reasons from the facts it is given instead of remembering history.
In kp26kit: `blind_terms`.

Pinned, deterministic local AI: models run locally through Ollama with temperature 0, top_k 1 and a fixed seed;
each model file is identified by its SHA-256 digest; every prompt and answer is saved with its hash; nothing is
sent to a cloud service. The Wizard uses the same settings for its "ollama" provider and saves every prompt and
answer with its hash.

Triple verification: every number, date and name in every generated sentence is traced to a computed fact; key
results are recomputed by a different route; parts of the run are executed again from scratch and must match.

## Vidya Open: a free offline learning app

Signed, learner-controlled offline updates: each release lists every file with its SHA-256 and one digest over
the list. Nothing updates by itself: a new version is downloaded next to the old one, every file is checked, and
the app switches only if all checks pass. In kp26kit: `release_manifest`, `check_release`.

Rebuild to the same bytes: the verifier checks every file hash and the Merkle root, then rebuilds a content pack
from source and requires the identical SHA-256.

Data stays on the device: learner profiles and progress are encrypted on the device and never sent anywhere.

## Regional Opportunity Finder

A safety policy in code, with nothing secretly hidden: a fingerprinted policy file sorts outputs into three
levels (never recommended, shown with a warning, shown normally). Anything held back is logged with the rank it
would have had. Warnings are added by code, not by the AI, so the AI cannot drop them.

An open benchmark: a rolling history test over fixed test years, fixed scoring, named methods to beat and a
leaderboard, with names hidden from the AI during the test.
