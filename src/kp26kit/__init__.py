# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""kp26kit: a small, dependency-free reference toolkit for the KP26 Method.

Seven jobs, one module each (plus `paths`, the one place that decides whether a file name stays inside a project):
  seeds     - master seed from the freeze date, SHA-256 sub-seeds, the two-seed rule
  hashing   - SHA-256 fingerprints, sha256sum-compatible checksum files, path-bound Merkle roots
  freeze    - freeze a study plan and report MATCHES_FREEZE or DEVIATION_FROM_FREEZE, incl. added files
  numcheck  - reject any number in a text that code did not compute (a screen of values)
  report    - render reports from named facts, so every number is bound to the output it came from
  guards    - future-data leak check and name-blinding check for AI prompts
  web       - offline web apps: release manifests, update checks, SRI values, precache manifests

Optional, and never imported by the seven modules above:
  wizard    - a guide that sets up, checks, drafts (with an AI model, if one is configured) and helps publish
              a project. AI output can never write a lock or checksum file. See docs/WIZARD.md.
"""
from .seeds import SeedCollision, assert_disjoint, master_seed_from_date, sub_seed
from .paths import UnsafePath, safe_name, safe_path
from .hashing import merkle_root, merkle_root_paths, sha256_bytes, sha256_file, verify_sums, write_sums
from .freeze import MATCHES, DEVIATION, FreezeBroken, freeze, require_freeze, status
from .numcheck import number_check
from .report import check_report, render
from .guards import blind_terms, future_leak_check
from .web import check_release, precache_manifest, release_digest, release_manifest, sri, write_precache_manifest

__version__ = "1.2.3+fixes"
__all__ = [
    "SeedCollision", "assert_disjoint", "master_seed_from_date", "sub_seed",
    "merkle_root", "merkle_root_paths", "sha256_bytes", "sha256_file", "verify_sums", "write_sums",
    "MATCHES", "DEVIATION", "FreezeBroken", "freeze", "require_freeze", "status",
    "number_check", "render", "check_report", "blind_terms", "future_leak_check", "check_release", "precache_manifest", "release_digest", "release_manifest", "sri",
    "write_precache_manifest", "UnsafePath", "safe_name", "safe_path", "__version__",
]
