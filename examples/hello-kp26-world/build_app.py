# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Build the Hello, KP26 World offline app (PWA) from the study's results.

    python examples/hello-kp26-world/build_app.py

It copies the counted facts into app/, writes the service worker with the fingerprint of every app file inside
it, writes the release list app/version.json, and then checks the result the way an installed app would.
Run it again and it writes the same bytes. It never uses the network.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
try:
    import kp26kit
except ImportError:                                   # not installed: use the copy in this repository
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    import kp26kit
from kp26kit.web import check_release, precache_manifest, release_manifest

APP_VERSION = "1.0.0"
PAGES = ["index.html", "style.css", "app.js", "manifest.webmanifest", "icon.svg", "icon-192.png", "icon-512.png", "facts.json"]


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def main(root: Path = HERE) -> int:
    app = root / "app"
    facts = root / "results" / "facts.json"
    if not facts.is_file():
        print("No results yet. Run hello.py first.")
        return 1
    write(app / "facts.json", facts.read_text(encoding="utf-8"))
    # The service worker carries the SHA-256 of every file it will cache, so it can refuse a changed one.
    cache_list = precache_manifest(app, PAGES, base_url=".")
    template = (root / "sw.template.js").read_text(encoding="utf-8")
    write(app / "sw.js", template.replace("/*RELEASE*/", json.dumps(cache_list, indent=2, sort_keys=True)))
    # The release list covers every file of the app, the service worker included.
    release = release_manifest(app, PAGES + ["sw.js"], APP_VERSION)
    write(app / "version.json", json.dumps(release, indent=2, sort_keys=True) + "\n")
    problems = check_release(app, release)
    if problems:
        print("KEEP THE OLD VERSION: " + "; ".join(problems))
        return 1
    print(f"Built app/ release {release['version']}: {len(release['files'])} files, digest {release['digest'][:16]}...")
    print("SAFE TO SWITCH: every file matches the release list.")
    print("Try it: python -m http.server 8026 --bind 127.0.0.1 --directory " + str(app))
    return 0


if __name__ == "__main__":
    sys.exit(main())
