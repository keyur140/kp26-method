# kp26kit reference

Python 3.10+, standard library only. Licence: AGPL-3.0-only, or a commercial licence.

| Module | Function | What it does |
|---|---|---|
| `seeds` | `master_seed_from_date("2026-10-26")` | `20261026` |
| | `sub_seed(master, *stream, bits=32)` | First 8 bytes of SHA-256 of `"master:stream..."`, modulo 2^bits. Stream names are text or whole numbers without `:` |
| | `assert_disjoint(dev, registered, key=None)` | Raises `SeedCollision` if any development item is also registered |
| `hashing` | `sha256_file(path)`, `sha256_bytes(data)` | Hex SHA-256 |
| | `write_sums(root, out="SHA256SUMS.txt")` | Fingerprints every tracked file, sha256sum format |
| | `verify_sums(root, sums_file, strict=False)` | List of `MISSING`, `CHANGED` (and `UNLISTED` if strict) |
| | `merkle_root_paths({path: digest})` | Rule kp26-v2: leaf = SHA-256(0x00‖path‖0x00‖digest), node = SHA-256(0x01‖left‖right), RFC 6962 layout |
| | `merkle_root(hex_digests)` | Rule kp26-v1, only to check v1.0.0 records (does not bind paths) |
| `freeze` | `freeze(root, paths, lock, label, frozen_on, master_seed=None, watch=())` | Writes a byte-reproducible lock file; `watch` folders also catch added files |
| | `status(root, lock)` | `(MATCHES_FREEZE, [])` or `(DEVIATION_FROM_FREEZE, [changes])`; also catches an edited lock |
| | `require_freeze(root, lock)` | Raises `FreezeBroken` on any deviation |
| `report` | `render(template, facts)` | Fills `{{fact:spec}}` placeholders; returns the text and a trace of which fact made each number |
| | `check_report(text, trace, facts)` | `EDITED`, `STALE` and `UNTRACED` numbers, and `BAD FACT` or `BAD TRACE` when an input cannot be trusted |
| `numcheck` | `number_check(text, computed, allowed=())` | Numbers in the text not explained by rounding, %, 1–3 significant figures, or a direction word |
| `guards` | `future_leak_check(build, rows, time_key, cutoff, value_keys, feature_time)` | Features at or before the cut-off that change when later data is multiplied by 50 |
| | `blind_terms(text, forbidden)` | Names, codes, years and month names found in an AI prompt |
| `web` | `release_manifest(root, files, version)` / `check_release(root, manifest)` | Offline-app update list and the check before switching |
| | `sri(path)`, `precache_manifest(root, files)` | Subresource Integrity value; `{url, revision}` precache list |

**Safe paths (v1.2.1):** `kp26kit.paths.safe_path(root, name)` is used by every function that opens a file named in a lock, checksum file or manifest. Names with `..`, absolute paths and links that leave the project raise `UnsafePath`. `status`, `verify` and `check-release` fail closed on damaged or unsupported files.

**The Wizard (optional, v1.2.0):** `python -m kp26kit wizard init | otla | ask | advise | build | audit | lock | publish | config`, and from v1.2.2 `runs | check | hook | wisdom`. It lives in `kp26kit.wizard`, and the modules above never import it. See [[The Wizard]].

**Command line:** `python -m kp26kit seed | sums | verify | merkle | freeze | status | numcheck | render | check-report | release | check-release | sri | precache`.
Every checking command exits with code 1 when a check fails, so it can stop a CI job.
