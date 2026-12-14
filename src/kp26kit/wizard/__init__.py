# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The KP26 Wizard: an optional guide that sets up, checks, drafts and helps publish a KP26 project.

The rule that shapes everything here: **an AI model may draft; only the kp26kit core may verify.**
The core modules (seeds, hashing, freeze, numcheck, report, guards, web) never import this package and never
talk to a model or the network. Inside the Wizard, AI output can only be saved through guard.safe_write(),
which refuses lock files, checksum files, freeze/, .git and anything outside the project. Freezing, fingerprinting
and uploading are done by fixed code after the person confirms.

Modules:
  config     local, git-ignored settings: provider none | claude | ollama
  llm        one HTTPS call with urllib; failures are reported, never hidden
  privacy    removes e-mails, phone numbers, ID numbers and keys from cloud prompts; finds secrets in files
  knowledge  local Markdown knowledge base with BM25 keyword search (method cards, the author's three books)
  guard      the write guard and the fixed code-audit rules
  study      a strict reader/writer for study.yaml
  scaffold   `wizard init`
  advise     `wizard advise` (read-only)
  build      `wizard ask`, `wizard audit`, `wizard build` with the self-healing loop and its log
  lock       `wizard lock`
  otla       `wizard otla`: community problems (docs/OTLA.md)
  publish    `wizard publish`: GitHub, OSF, Zenodo, ORCID
  orcid      ORCID iD checksum
"""
from .advise import Finding, advise
from .build import BuildResult, ask, audit, build
from .config import load_config
from .guard import ProtectedPath, rule_audit, safe_write
from .knowledge import search
from .llm import WIZARD_ERROR, LLMResult, complete
from .lock import lock
from .otla import start_otla
from .privacy import redact
from .scaffold import init_project

__all__ = ["Finding", "advise", "BuildResult", "ask", "audit", "build", "load_config", "ProtectedPath", "rule_audit",
           "safe_write", "search", "WIZARD_ERROR", "LLMResult", "complete", "lock", "start_otla", "redact", "init_project"]
