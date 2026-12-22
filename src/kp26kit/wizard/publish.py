# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""`wizard publish`: check, prepare, guide, and only then (if the person says so) upload.

Four stages, each stricter than the last:

  preflight()  read-only. The freeze must exist and match, SHA256SUMS.txt must exist and verify, and `advise`
               must have nothing left to fix (no secrets, valid ORCID iD, ...). Any blocker stops everything.
  prepare()    writes only into publish/: a byte-reproducible zip of the project with its SHA-256, the text to
               paste into an OSF registration (with the lock's Merkle root), Zenodo metadata, and one
               step-by-step guide for connecting GitHub, OSF, Zenodo and ORCID. No network.
  guide        the same steps printed on screen (`wizard publish --service zenodo`).
  upload_*()   real network calls. Each needs (a) a token in an environment variable, never in a file,
               (b) a passing preflight, and (c) the person typing the service's name when asked.

What an upload does, and deliberately does not do:
  GitHub   creates an empty PRIVATE repository and prints the git commands. Making it public is the person's click.
  OSF      creates a PRIVATE project and uploads the zip and its .sha256. Registration (permanent) stays manual.
  Zenodo   creates a DRAFT deposit with the files and metadata. Pressing "Publish" (a permanent DOI) stays manual.
  ORCID    no upload exists: ORCID does not let a personal script write to a record. The Wizard checks the iD
           and explains how Zenodo and OSF records reach it.

What never goes into a package: secrets and local settings at any depth (.env files, wizard_config.json, private
keys, credential files), the Wizard's drafts, and symbolic links (a link could pull in a file from outside the
project). After the zip is built its contents are scanned again for keys and tokens; one hit stops everything.
Upload requests never follow redirects, and a token is only ever sent to the service's own https address.

Nothing here is decided by an AI model, and no AI output is uploaded unless the person froze it first.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable

from ..freeze import MATCHES, status
from ..hashing import real_files, sha256_file, tracked_files
from ..paths import UnsafePath
from .advise import LOCK, Finding, advise
from .llm import no_redirect_opener
from .orcid import normalise, orcid_problem
from .privacy import secret_kinds
from .study import read_study

SERVICES = ("github", "osf", "zenodo", "orcid")
TOKEN_ENV = {"github": ("KP26_GITHUB_TOKEN", "GITHUB_TOKEN"), "osf": ("OSF_TOKEN",),
             "zenodo": ("ZENODO_TOKEN",), "zenodo-sandbox": ("ZENODO_SANDBOX_TOKEN",)}
NEVER_PACKAGE = ("publish/*", "wizard_drafts/*", "*.pyc", "*__pycache__*", ".pytest_cache/*", "*/.pytest_cache/*", ".git/*")
# File names that are left out wherever they sit in the project (matched on the last part of the path, lower-cased).
NEVER_NAMES = ("wizard_config.json", ".env", ".env.*", "*.env", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore",
               "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", ".netrc", ".npmrc", ".pypirc", ".htpasswd",
               "credentials", "credentials.json", "client_secret*.json", "service-account*.json", "secrets.*", "*.kdbx")
NEVER_PARTS = {".git", ".ssh", ".aws", ".gnupg", ".azure", ".kube", "__pycache__", "node_modules", ".venv", "venv"}
OUT = "publish"

HttpTransport = Callable[[str, str, dict, bytes | None, float], tuple[int, bytes]]


class PublishRefused(RuntimeError):
    """The upload was not attempted (or was stopped), and the reason is in the message."""


def urllib_http(method: str, url: str, headers: dict, body: bytes | None, timeout: float) -> tuple[int, bytes]:
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with no_redirect_opener().open(req, timeout=timeout) as resp:  # noqa: S310 (fixed service addresses, no redirects)
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


# ------------------------------------------------------------------------------------------------ preflight
def preflight(root: str | Path) -> tuple[list[str], list[Finding]]:
    """Return (blockers, all findings). Publishing may go ahead only when blockers is empty. Reads only."""
    root = Path(root)
    findings = advise(root)
    blockers = [f.message for f in findings if f.level == "FAIL"]
    if not (root / LOCK).is_file():
        blockers.append("Not frozen: there is no freeze/FREEZE.json. Run: python -m kp26kit wizard lock")
    else:
        try:
            if status(root, LOCK)[0] != MATCHES:
                pass                                   # already reported by advise as a FAIL
        except (ValueError, KeyError, OSError):
            pass
    if not (root / "SHA256SUMS.txt").is_file():
        blockers.append("No SHA256SUMS.txt. Run: python -m kp26kit sums .")
    if not (root / "study.yaml").is_file():
        blockers.append("No study.yaml. Run: python -m kp26kit wizard init")
    return blockers, findings


# -------------------------------------------------------------------------------------------------- prepare
def excluded(name: str) -> bool:
    """True for a file that must never be packaged, wherever it sits in the project."""
    parts = name.split("/")
    last = parts[-1].lower()
    return (any(fnmatch.fnmatchcase(name, pat) for pat in NEVER_PACKAGE) or bool(NEVER_PARTS & set(parts[:-1]))
            or any(fnmatch.fnmatchcase(last, pat) for pat in NEVER_NAMES))


def package_files(root: Path) -> list[str]:
    """Tracked files (or every file outside git), links included so that build_zip can refuse them, minus exclusions."""
    names = tracked_files(root, include_links=True)
    if not names:                                       # e.g. an untracked folder inside someone else's git checkout
        names = sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink())
    return [n for n in names if not excluded(n)]


def scan_zip(path: Path) -> list[str]:
    """Look inside every file of a finished package, whatever its size, for keys and tokens. Returns "name: KIND"."""
    hits = []
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            with z.open(info) as fh:
                hits += [f"{info.filename}: {kind}" for kind in secret_kinds(fh)]
    return hits


_TOP = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+\-]{0,199}")


def package_top(top: str) -> str:
    """The one folder every file of a package sits in. It comes from study.yaml, so it must be one plain name: with
    "../" in it, unpacking the zip (or writing it) could reach outside the folder the person chose."""
    if not _TOP.fullmatch(top) or ".." in top or top.endswith("."):
        raise PublishRefused(f"Not packaged: {top!r} is not a plain package name. In study.yaml, slug and version may "
                             "use letters, digits, dot, dash, underscore and plus, and must start with a letter or digit.")
    return top


def build_zip(root: Path, out: Path, top: str) -> str:
    """Fixed timestamps, order and permissions: the same files always give the same zip bytes and SHA-256.

    Refuses (PublishRefused, and no zip is left behind) if a file is a symbolic link, leads outside the project,
    if `top` is not one plain folder name, or if the finished package contains what looks like a key or token."""
    package_top(top)
    try:
        files = real_files(root, package_files(root))
    except UnsafePath as e:
        raise PublishRefused(f"Not packaged: {e}. A package holds real files inside the project only; "
                             f"replace the link with the file itself or remove it.") from None
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name, path in files:
                info = zipfile.ZipInfo(f"{top}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, path.read_bytes(), compresslevel=9)
        hits = scan_zip(out)
    except BaseException:
        out.unlink(missing_ok=True)
        raise
    if hits:
        out.unlink(missing_ok=True)
        raise PublishRefused("Not packaged: the package would contain what looks like a secret:\n- " + "\n- ".join(hits[:20])
                             + "\nRemove it and revoke that key at the provider.")
    return sha256_file(out)


def zenodo_metadata(root: Path, study: dict) -> dict:
    meta = {}
    if (root / ".zenodo.json").is_file():
        meta = json.loads((root / ".zenodo.json").read_text(encoding="utf-8"))
    meta.setdefault("title", study.get("name", "Untitled KP26 project"))
    meta.setdefault("upload_type", "software")
    meta.setdefault("description", study.get("question") or study.get("hypothesis") or meta["title"])
    creator = {"name": study.get("author") or "FILL IN: Family name, Given names"}
    if study.get("orcid"):
        creator["orcid"] = normalise(str(study["orcid"]))
    meta.setdefault("creators", [creator])
    meta.setdefault("access_right", "open")
    meta["version"] = str(study.get("version", "0.1.0"))
    if isinstance(meta.get("license"), str):
        meta["license"] = meta["license"].lower()
    return meta


def osf_text(study: dict, lock: dict, zip_name: str, digest: str) -> str:
    name, version = study.get("name", "Untitled"), study.get("version", "0.1.0")
    return f"""# OSF registration text: {name} v{version}

Paste this into an OSF **Open-Ended Registration** (or use it to fill the OSF Preregistration form).
A registration is permanent and public: read it once more before you submit. Nothing here was sent anywhere.

## Title

{name} (version {version})

## Summary

**Question.** {study.get("question") or "FILL IN from PLAN.md section 1."}

**What is expected.** {study.get("hypothesis") or "FILL IN from PLAN.md section 2."}

**What is registered.** The study plan (PLAN.md), its settings (study.yaml) and the analysis code and tests, frozen on
{lock.get("frozen_on")} before the confirmatory data was opened. The freeze covers {len(lock.get("files", {}))} files and has the
Merkle root (rule {lock.get("merkle_rule", "kp26-v1")})

`{lock.get("merkle_root")}`

The package deposited with this registration is `{zip_name}`, with SHA-256

`{digest}`

**Seeds.** Master seed {lock.get("master_seed")} (the freeze date). Every other seed is derived from it with SHA-256
(kp26kit `sub_seed`). Development runs use the separate seed {study.get("dev_seed")}.

**Method.** This study follows the KP26 Method (https://github.com/keyur140/kp26-method): the plan is frozen first, all
randomness comes from one master seed, every file is fingerprinted with SHA-256, code writes every reported number,
a known-answer check and a null check must pass before results count, and every outcome is reported, including null
and negative results and any deviation from this plan.

**Honest limits.** The freeze makes the plan checkable, not correct. FILL IN the limits that apply to this study.

**AI assistance.** FILL IN: say plainly whether an AI model drafted code or text (see logs/WIZARD_LOG.jsonl), and that
the author checked it and takes responsibility for it.

## How to check this registration

```
sha256sum {zip_name}                      # must print the SHA-256 above
python -m kp26kit status freeze/FREEZE.json    # must print MATCHES_FREEZE
python -m kp26kit verify . --strict            # must print VERIFIED
```
"""


GUIDES = {
    "github": """## GitHub: the home of the code

1. Make a free account at https://github.com/signup if you do not have one.
2. Create a token: https://github.com/settings/personal-access-tokens/new (fine-grained). Repository access:
   "All repositories" or the one you will create. Permissions: Administration = Read and write, Contents = Read and write.
3. Put the token in an environment variable for this terminal only (never in a file):
     Linux/macOS:  export GITHUB_TOKEN=paste-it-here
     Windows:      $env:GITHUB_TOKEN = "paste-it-here"
4. Create the repository (private) and get the git commands:
     python -m kp26kit wizard publish --upload github
5. Push with the printed git commands, look at the repository in your browser, and only then make it public
   (Settings > General > Danger Zone > Change visibility). Public is your decision and your click.
6. Turn on the tests: copy .github/workflows from kp26-method if you want CI to check the freeze and checksums.
""",
    "osf": """## OSF: the public, timestamped registration

1. Make a free account at https://osf.io/register (you can sign in with ORCID).
2. In your OSF profile, add your ORCID iD (Settings > Profile information > Social).
3. Create a token: https://osf.io/settings/tokens with the scope osf.full_write. Then:
     export OSF_TOKEN=paste-it-here
4. Create a private OSF project and upload the package:
     python -m kp26kit wizard publish --upload osf
5. Register (by hand, because it is permanent): in the project, Registrations > New registration >
   Open-Ended Registration, paste publish/OSF_REGISTRATION.md, and submit. OSF then gives the registration a DOI.
6. Write that DOI into README.md and CITATION.cff as a new version. Do not edit frozen files to do it.
""",
    "zenodo": """## Zenodo: the archive with a DOI for each release

The easy way (no token): connect Zenodo to GitHub once.
1. Sign in at https://zenodo.org with GitHub or ORCID.
2. Open https://zenodo.org/account/settings/github/ , press Sync, and flip the switch ON for your repository.
   The repository must be public. Do this BEFORE you create the release, or no DOI is made.
3. On GitHub, create a release (Releases > Draft a new release, tag v1.0.0). Zenodo archives it and gives it a DOI.
   The .zenodo.json file in the project supplies the title, authors, ORCID iD and licence.

The direct way (a draft you publish by hand):
1. Try it first on the test site: https://sandbox.zenodo.org (separate account and token; DOIs there are not real).
2. Create a token: https://zenodo.org/account/settings/applications/tokens/new/ with the scope deposit:write. Then:
     export ZENODO_TOKEN=paste-it-here          (sandbox: export ZENODO_SANDBOX_TOKEN=...)
3. Create a DRAFT deposit with the package and metadata:
     python -m kp26kit wizard publish --upload zenodo            (add --sandbox to practise)
4. Open the draft link, read it, and press Publish yourself. A published record and its DOI can never be deleted.
""",
    "orcid": """## ORCID: the iD that ties the work to you

1. Get a free iD at https://orcid.org/register . It looks like 0000-0002-1825-0097.
2. Check it and put it in the project:  set  orcid: "your-id"  in study.yaml before the freeze. The Wizard checks the
   last character (a checksum) so a typing mistake is caught, and writes the iD into CITATION.cff and .zenodo.json.
3. Let DOIs reach your record automatically: sign in at https://orcid.org , go to Works > Add > Search & link >
   DataCite, and grant permission, including automatic updates. Zenodo and OSF DOIs are DataCite DOIs, so every
   future record that carries your ORCID iD is then added to your record without typing.
4. To add one work now: Works > Add > Add DOI, and paste the DOI from Zenodo or OSF.
5. Sign in to OSF and Zenodo with ORCID, or add the iD in both profiles, so the three accounts point at each other.

There is no upload step here: ORCID only lets member organisations write to a record, not a personal script.
""",
}


def guide(service: str = "all") -> str:
    names = SERVICES if service == "all" else (service,)
    head = ("# Publishing steps\n\nOrder that works: ORCID (once) > GitHub > Zenodo switch > OSF registration > GitHub release.\n"
            "Tokens go in environment variables for one terminal session. Never save a token in a file.\n\n")
    return head + "\n".join(GUIDES[n] for n in names)


def prepare(root: str | Path) -> dict:
    """Write the publishing kit into publish/. Refuses if preflight has blockers. No network."""
    root = Path(root)
    blockers, _ = preflight(root)
    if blockers:
        raise PublishRefused("Not ready to publish:\n- " + "\n- ".join(blockers))
    study = read_study(root / "study.yaml")
    lock = json.loads((root / LOCK).read_text(encoding="utf-8"))
    top = package_top(f"{study.get('slug', 'kp26-project')}-v{study.get('version', '0.1.0')}")
    out = root / OUT
    out.mkdir(exist_ok=True)
    zip_path = out / f"{top}.zip"
    digest = build_zip(root, zip_path, top)
    sha_path = out / f"{top}.zip.sha256"
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8", newline="\n")
    (out / "OSF_REGISTRATION.md").write_text(osf_text(study, lock, zip_path.name, digest), encoding="utf-8", newline="\n")
    (out / "PUBLISHING_STEPS.md").write_text(guide("all"), encoding="utf-8", newline="\n")
    meta = zenodo_metadata(root, study)
    (out / "zenodo_metadata.json").write_text(json.dumps({"metadata": meta}, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8", newline="\n")
    return {"zip": str(zip_path), "sha256_file": str(sha_path), "sha256": digest, "merkle_root": lock.get("merkle_root"),
            "osf_text": str(out / "OSF_REGISTRATION.md"), "steps": str(out / "PUBLISHING_STEPS.md"),
            "zenodo_metadata": meta, "study": study, "files": len(package_files(root))}


# --------------------------------------------------------------------------------------------------- upload
def get_token(service: str, env: dict | None = None) -> str:
    env = os.environ if env is None else env
    for name in TOKEN_ENV[service]:
        if env.get(name):
            return env[name]
    raise PublishRefused(f"No token: set the {' or '.join(TOKEN_ENV[service])} environment variable. "
                         f"See: python -m kp26kit wizard publish --service {service.split('-')[0]}")


def require_confirmation(service: str, what: str, confirm: Callable[[str], str] | None) -> None:
    """The person must type the service name. Anything else, or no way to ask, refuses."""
    if confirm is None:
        raise PublishRefused(f"Nothing was uploaded: {what} needs your explicit confirmation.")
    typed = confirm(f"This will {what}.\nType '{service}' to go ahead, or anything else to stop: ")
    if (typed or "").strip().lower() != service:
        raise PublishRefused("Nothing was uploaded: confirmation was not given.")


def _call(transport, method, url, headers, body, ok=(200, 201), what="request"):
    status_code, raw = (transport or urllib_http)(method, url, headers, body, 120.0)
    if status_code not in ok:
        detail = raw[:300].decode("utf-8", "replace")
        raise PublishRefused(f"{what} failed with HTTP {status_code}: {detail}")
    try:
        return json.loads(raw.decode("utf-8")) if raw.strip() else {}
    except ValueError:
        return {}


def git_commands(clone_url: str, message: str = "First frozen version") -> list[list[str]]:
    return [["git", "init", "-b", "main"], ["git", "add", "-A"], ["git", "commit", "-m", message],
            ["git", "remote", "add", "origin", clone_url], ["git", "push", "-u", "origin", "main"]]


def upload_github(root, env=None, transport: HttpTransport | None = None, confirm=None, name: str | None = None) -> dict:
    """Create an empty private repository. Returns its address and the git commands to push with."""
    kit = prepare(root)
    token = get_token("github", env)
    repo = name or kit["study"].get("slug", "kp26-project")
    require_confirmation("github", f"create the PRIVATE GitHub repository '{repo}' in your account", confirm)
    body = {"name": repo, "private": True, "auto_init": False,
            "description": (kit["study"].get("name") or repo)[:300]}
    data = _call(transport, "POST", "https://api.github.com/user/repos",
                 {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                  "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json", "User-Agent": "kp26kit-wizard"},
                 json.dumps(body).encode("utf-8"), ok=(201,), what="Creating the GitHub repository")
    return {"service": "github", "url": data.get("html_url"), "private": data.get("private", True),
            "git": git_commands(data.get("clone_url", "")),
            "next": "Push with the git commands, check the repository in your browser, then make it public yourself."}


def upload_osf(root, env=None, transport: HttpTransport | None = None, confirm=None) -> dict:
    """Create a private OSF project and upload the zip and its .sha256. Registration stays manual."""
    kit = prepare(root)
    token = get_token("osf", env)
    title = kit["study"].get("name", "KP26 project")
    require_confirmation("osf", f"create the PRIVATE OSF project '{title}' and upload {Path(kit['zip']).name}", confirm)
    auth = {"Authorization": f"Bearer {token}", "User-Agent": "kp26kit-wizard"}
    node = _call(transport, "POST", "https://api.osf.io/v2/nodes/", dict(auth, **{"Content-Type": "application/vnd.api+json"}),
                 json.dumps({"data": {"type": "nodes", "attributes": {"title": title, "category": "project", "public": False,
                                                                      "description": kit["study"].get("question") or ""}}}).encode("utf-8"),
                 ok=(201,), what="Creating the OSF project")
    node_id = str(node["data"]["id"])
    if not node_id.isalnum():
        raise PublishRefused("OSF answered with an unexpected project id; nothing was uploaded.")
    uploaded = []
    for path in (kit["zip"], kit["sha256_file"]):
        p = Path(path)
        url = (f"https://files.osf.io/v1/resources/{node_id}/providers/osfstorage/?kind=file&name="
               + urllib.parse.quote(p.name))
        _call(transport, "PUT", url, dict(auth, **{"Content-Type": "application/octet-stream"}), p.read_bytes(),
              what=f"Uploading {p.name} to OSF")
        uploaded.append(p.name)
    return {"service": "osf", "url": f"https://osf.io/{node_id}/", "private": True, "uploaded": uploaded,
            "next": "Open the project, then register by hand: Registrations > New registration > Open-Ended Registration, "
                    "and paste publish/OSF_REGISTRATION.md. A registration is permanent."}


def upload_zenodo(root, env=None, transport: HttpTransport | None = None, confirm=None, sandbox: bool = False) -> dict:
    """Create a DRAFT Zenodo deposit with files and metadata. It is never published from here."""
    kit = prepare(root)
    token = get_token("zenodo-sandbox" if sandbox else "zenodo", env)
    site = "https://sandbox.zenodo.org" if sandbox else "https://zenodo.org"
    require_confirmation("zenodo", f"create a DRAFT deposit on {site} and upload {Path(kit['zip']).name} (not published)", confirm)
    auth = {"Authorization": f"Bearer {token}", "User-Agent": "kp26kit-wizard"}
    dep = _call(transport, "POST", f"{site}/api/deposit/depositions", dict(auth, **{"Content-Type": "application/json"}), b"{}",
                ok=(201,), what="Creating the Zenodo draft")
    bucket, uploaded = str(dep["links"]["bucket"]), []
    if urllib.parse.urlsplit(bucket).scheme != "https" or urllib.parse.urlsplit(bucket).hostname != urllib.parse.urlsplit(site).hostname:
        raise PublishRefused(f"Zenodo answered with an upload address outside {site}; the token was not sent there.")
    for path in (kit["zip"], kit["sha256_file"]):
        p = Path(path)
        _call(transport, "PUT", f"{bucket}/{urllib.parse.quote(p.name)}",
              dict(auth, **{"Content-Type": "application/octet-stream"}), p.read_bytes(), what=f"Uploading {p.name} to Zenodo")
        uploaded.append(p.name)
    _call(transport, "PUT", f"{site}/api/deposit/depositions/{dep['id']}", dict(auth, **{"Content-Type": "application/json"}),
          json.dumps({"metadata": kit["zenodo_metadata"]}).encode("utf-8"), ok=(200,), what="Saving the Zenodo metadata")
    return {"service": "zenodo", "url": dep["links"].get("html", f"{site}/uploads/{dep['id']}"), "draft": True,
            "sandbox": sandbox, "uploaded": uploaded,
            "next": "Open the draft, read every field, and press Publish yourself. A published DOI can never be deleted."}


def check_orcid(root) -> dict:
    """No network. Checks the iD in study.yaml and reports where it is (and is not) written in the project."""
    root = Path(root)
    study = read_study(root / "study.yaml") if (root / "study.yaml").is_file() else {}
    iD = normalise(str(study.get("orcid") or ""))
    if not iD:
        return {"service": "orcid", "ok": False, "orcid": "", "message": "No ORCID iD in study.yaml.", "in_files": []}
    problem = orcid_problem(iD)
    found = [n for n in ("CITATION.cff", ".zenodo.json") if (root / n).is_file() and iD in (root / n).read_text(encoding="utf-8")]
    return {"service": "orcid", "ok": not problem, "orcid": iD, "in_files": found,
            "message": problem or f"{iD} is well formed and its check character is right."}
