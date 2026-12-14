# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The Wizard's local settings: which AI to use, if any.

Settings live in `wizard_config.json` in the project folder (or `~/.kp26kit/wizard_config.json`). The file is
listed in the project's .gitignore by `wizard init` and `wizard config`, and `wizard advise` warns if it is not.
API keys are read from environment variables first (ANTHROPIC_API_KEY). A key written in the file still works,
but advise and publish warn about it, because a key in a file is one `git add` away from being public.

provider "none"    no AI: the Wizard works in manual, template-driven mode and says so.
provider "claude"  Anthropic's Messages API over HTTPS (urllib, no SDK, so kp26kit keeps zero dependencies).
provider "ollama"  a local model through Ollama; nothing leaves the machine.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

CONFIG_NAME = "wizard_config.json"
PROVIDERS = ("none", "claude", "ollama")

DEFAULTS = {
    "provider": "none",
    "model": "claude-opus-5-5",
    "api_url": "https://api.anthropic.com/v1/messages",
    "api_key_env": "ANTHROPIC_API_KEY",
    "effort": "medium",
    "fallbacks": "default",
    "max_tokens": 16000,
    "timeout": 600,
    "local_url": "http://localhost:11434/api/generate",
    "local_model": "llama3.1:8b",
    "local_seed": 20261214,
    "redact": True,
}

TEMPLATE = {
    "provider": "none",
    "model": DEFAULTS["model"],
    "api_key_env": DEFAULTS["api_key_env"],
    "effort": DEFAULTS["effort"],
    "local_url": DEFAULTS["local_url"],
    "local_model": DEFAULTS["local_model"],
    "redact": True,
    "_help": "provider: none | claude | ollama. Put the Claude key in the ANTHROPIC_API_KEY environment "
             "variable, not in this file. This file must stay out of git (it is in .gitignore).",
}


class ConfigError(ValueError):
    """The config file exists but cannot be used."""


def config_paths(root: str | Path) -> list[Path]:
    return [Path(root) / CONFIG_NAME, Path.home() / ".kp26kit" / CONFIG_NAME]


def load_config(root: str | Path = ".", env: dict | None = None) -> dict:
    """Defaults, overlaid by the first config file found, plus the API key from the environment.

    The returned dict has "source" (the file used, or None) and "api_key" (or None)."""
    env = os.environ if env is None else env
    cfg = dict(DEFAULTS)
    cfg["source"] = None
    for p in config_paths(root):
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                raise ConfigError(f"{p} is not valid JSON: {e}") from e
            if not isinstance(data, dict):
                raise ConfigError(f"{p} must hold a JSON object")
            cfg.update({k: v for k, v in data.items() if not k.startswith("_")})
            cfg["source"] = str(p)
            break
    if cfg["provider"] not in PROVIDERS:
        raise ConfigError(f"provider must be one of {', '.join(PROVIDERS)}, not {cfg['provider']!r}")
    cfg["key_in_file"] = bool(cfg.get("api_key"))
    cfg["api_key"] = env.get(cfg["api_key_env"]) or cfg.get("api_key") or None
    return cfg


def is_cloud(cfg: dict) -> bool:
    return cfg.get("provider") == "claude"


def ensure_gitignored(root: str | Path, names=(CONFIG_NAME, ".env", "wizard_drafts/")) -> list[str]:
    """Add the given names to root/.gitignore if missing. Returns the names added."""
    gi = Path(root) / ".gitignore"
    lines = gi.read_text(encoding="utf-8").splitlines() if gi.is_file() else []
    added = [n for n in names if n not in lines]
    if added:
        text = "\n".join(lines + (["", "# KP26 Wizard: local settings and secrets, never commit"] if lines else []) + added)
        gi.write_text(text.strip("\n") + "\n", encoding="utf-8", newline="\n")
    return added


def write_config_template(root: str | Path, provider: str = "none") -> Path:
    """Write a starter wizard_config.json (never with a key) and make sure git ignores it."""
    if provider not in PROVIDERS:
        raise ConfigError(f"provider must be one of {', '.join(PROVIDERS)}")
    p = Path(root) / CONFIG_NAME
    if p.exists():
        raise FileExistsError(f"{p} already exists; edit it by hand")
    data = dict(TEMPLATE, provider=provider)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    ensure_gitignored(root)
    return p
