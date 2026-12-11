# kp26kit reference

Python 3.10+, standard library only. Licence: AGPL-3.0-only, or a commercial licence.

| Module | Function | What it does |
|---|---|---|
| `seeds` | `master_seed_from_date("2026-10-26")` | `20261026` |
| | `sub_seed(master, *stream, bits=32)` | First 8 bytes of SHA-256 of `"master:stream..."`, modulo 2^bits |
| | `assert_disjoint(dev, registered, key=None)` | Raises `SeedCollision` if any development item is also registered |
| `hashing` | `sha256_file(path)`, `sha256_bytes(data)` | Hex SHA-256 |
| | `write_sums(root, out="SHA256SUMS.txt")` | Fingerprints every tracked file, sha256sum format |
| | `verify_sums(root, sums_file, strict=False)` | List of `MISSING`, `CHANGED` (and `UNLISTED` if strict) |
| | `merkle_root(hex_digests)` | Pairwise SHA-256 of raw digests; odd last node paired with itself |
| `freeze` | `freeze(root, paths, lock, label, frozen_on, master_seed=None)` | Writes a byte-reproducible lock file |
| | `status(root, lock)` | `(MATCHES_FREEZE, [])` or `(DEVIATION_FROM_FREEZE, [changes])`; also catches an edited lock |
| | `require_freeze(root, lock)` | Raises `FreezeBroken` on any deviation |
| `numcheck` | `number_check(text, computed, allowed=())` | Numbers in the text not explained by rounding, %, 1–3 significant figures, or a direction word |
| `guards` | `future_leak_check(build, rows, time_key, cutoff, value_keys, feature_time)` | Features at or before the cut-off that change when later data is multiplied by 50 |
| | `blind_terms(text, forbidden)` | Names, codes, years and month names found in an AI prompt |
| `web` | `release_manifest(root, files, version)` / `check_release(root, manifest)` | Offline-app update list and the check before switching |
| | `sri(path)`, `precache_manifest(root, files)` | Subresource Integrity value; `{url, revision}` precache list |

**Command line:** `python -m kp26kit seed | sums | verify | merkle | freeze | status | numcheck | release | check-release | sri | precache`.
Every checking command exits with code 1 when a check fails, so it can stop a CI job.
