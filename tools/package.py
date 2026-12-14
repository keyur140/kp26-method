# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build a byte-reproducible zip of every tracked file, for the OSF deposit, and print its SHA-256.

usage: python tools/package.py OUT_DIR
The zip uses fixed timestamps and file order, so the same commit always gives the same bytes and fingerprint.
It holds real files only: a tracked symbolic link, or a path that leaves the repository, stops the build.
So does any tracked file that contains what looks like an API key, a token or a private key.
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kp26kit import __version__, sha256_file  # noqa: E402
from kp26kit.hashing import real_files, tracked_files  # noqa: E402
from kp26kit.wizard.privacy import find_secrets  # noqa: E402

if __name__ == "__main__":
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"kp26-method-v{__version__}.zip"
    files = real_files(ROOT, tracked_files(ROOT, include_links=True))
    hits = [f"{name}: {kind}" for name, path in files
            for kind in sorted({k for k, _ in find_secrets(path.read_bytes().decode("utf-8", "ignore"))})]
    if hits:
        sys.exit("NOT PACKAGED: these tracked files contain what looks like a secret:\n  " + "\n  ".join(hits))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, path in files:
            info = zipfile.ZipInfo(f"kp26-method-v{__version__}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes(), compresslevel=9)
    digest = sha256_file(out)
    (out_dir / (out.name + ".sha256")).write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(f"{digest}  {out}")
