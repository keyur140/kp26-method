# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""kp26kit: a small, dependency-free reference toolkit for the KP26 Method.

Six jobs, one module each:
  seeds     - master seed from the freeze date, SHA-256 sub-seeds, the two-seed rule
  hashing   - SHA-256 fingerprints, sha256sum-compatible checksum files, Merkle roots
  freeze    - freeze a study plan and report MATCHES_FREEZE or DEVIATION_FROM_FREEZE
  numcheck  - reject any number in a text that code did not compute
  guards    - future-data leak check and name-blinding check for AI prompts
  web       - offline web apps: release manifests, update checks, SRI values, precache manifests
"""
from .seeds import SeedCollision, assert_disjoint, master_seed_from_date, sub_seed
from .hashing import merkle_root, sha256_bytes, sha256_file, verify_sums, write_sums
from .freeze import MATCHES, DEVIATION, FreezeBroken, freeze, require_freeze, status
from .numcheck import number_check
from .guards import blind_terms, future_leak_check
from .web import check_release, precache_manifest, release_digest, release_manifest, sri, write_precache_manifest

__version__ = "1.0.0"
__all__ = [
    "SeedCollision", "assert_disjoint", "master_seed_from_date", "sub_seed",
    "merkle_root", "sha256_bytes", "sha256_file", "verify_sums", "write_sums",
    "MATCHES", "DEVIATION", "FreezeBroken", "freeze", "require_freeze", "status",
    "number_check", "blind_terms", "future_leak_check", "check_release", "precache_manifest", "release_digest", "release_manifest", "sri",
    "write_precache_manifest", "__version__",
]
