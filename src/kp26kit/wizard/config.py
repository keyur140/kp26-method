# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""The Wizard's settings: which AI to use, if any, and who is allowed to decide what.

Two files, two levels of trust:

  ~/.kp26kit/wizard_config.json   YOURS. Read first. May set everything, including where your key is sent.
  <project>/wizard_config.json    THE PROJECT'S. A project can come from anyone (a download, a clone, a zip), so
                                  it may set only harmless preferences: provider, model, effort, fallbacks,
                                  max_tokens, timeout, local_model, local_seed. It may switch redaction ON,
                                  never off.

A project file can therefore never choose the address your API key is sent to (api_url), the environment
variable the key is read from (api_key_env), the key itself (api_key), the address of the "local" model
(local_url), or switch redaction off. Such lines are ignored and reported in cfg["ignored"], and the Wizard
prints them. The address of every cloud call is shown before the call is made.

API keys are read from environment variables first (ANTHROPIC_API_KEY). A key written in YOUR file still works,
but advise and publish warn about it.

provider "none"    no AI: the Wizard works in manual, template-driven mode and says so.
provider "claude"  Anthropic's Messages API over HTTPS (urllib, no SDK, so kp26kit keeps zero dependencies).
provider "ollama"  a local model through Ollama. If local_url is not this computer (localhost), the call is
                   treated as a cloud call: warning, redaction and a question first.
"""
from __future__ import annotations

import json
import os
import urllib.parse
from pathlib import Path

CONFIG_NAME = "wizard_config.json"
PROVIDERS = ("none", "claude", "ollama")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
OFFICIAL_API_URL = "https://api.anthropic.com/v1/messages"

DEFAULTS = {
    "provider": "none",
    "model": "claude-opus-5-5",
    "api_url": OFFICIAL_API_URL,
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

# What a project's own file may set. Everything else is the user's decision (the file in the home folder).
PROJECT_KEYS = ("provider", "model", "effort", "fallbacks", "max_tokens", "timeout", "local_model", "local_seed")
LOOPBACK = ("localhost", "127.0.0.1", "::1")

TEMPLATE = {
    "provider": "none",
    "model": DEFAULTS["model"],
    "effort": DEFAULTS["effort"],
    "local_model": DEFAULTS["local_model"],
    "_help": "provider: none | claude | ollama. Put the Claude key in the ANTHROPIC_API_KEY environment "
             "variable, not in this file. This file must stay out of git (it is in .gitignore). A project file "
             "may set only: " + ", ".join(PROJECT_KEYS) + " (and \"redact\": true). Addresses, key settings and "
             "switching redaction off belong in ~/.kp26kit/wizard_config.json.",
}


class ConfigError(ValueError):
    """The config file exists but cannot be used."""


def user_config_path(home: str | Path | None = None) -> Path:
    return (Path(home) if home is not None else Path.home()) / ".kp26kit" / CONFIG_NAME


def config_paths(root: str | Path, home: str | Path | None = None) -> list[Path]:
    """[the user's own file, the project's file]: the order they are read in."""
    return [user_config_path(home), Path(root) / CONFIG_NAME]


def _read(p: Path) -> dict:
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise ConfigError(f"{p} is not valid JSON: {e}") from e
    if not isinstance(data, dict):
        raise ConfigError(f"{p} must hold a JSON object")
    return {k: v for k, v in data.items() if isinstance(k, str) and not k.startswith("_")}


def _host(url: object) -> str:
    try:
        return (urllib.parse.urlsplit(str(url)).hostname or "").lower()
    except ValueError:
        return ""


def _validate(cfg: dict) -> None:
    if cfg["provider"] not in PROVIDERS:
        raise ConfigError(f"provider must be one of {', '.join(PROVIDERS)}, not {cfg['provider']!r}")
    for key in ("model", "local_model", "api_key_env"):
        if not isinstance(cfg[key], str) or not cfg[key].strip():
            raise ConfigError(f"{key} must be text")
    if cfg["effort"] is not None and cfg["effort"] not in EFFORTS:
        raise ConfigError(f"effort must be one of {', '.join(EFFORTS)} or null")
    if cfg["fallbacks"] not in (None, "default"):
        raise ConfigError('fallbacks must be "default" or null')
    for key, low, high in (("max_tokens", 1, 128000), ("timeout", 1, 3600), ("local_seed", 0, 2 ** 63)):
        v = cfg[key]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not low <= v <= high:
            raise ConfigError(f"{key} must be a number between {low} and {high}")
    if not isinstance(cfg["redact"], bool):
        raise ConfigError("redact must be true or false")
    api = urllib.parse.urlsplit(str(cfg["api_url"]))
    if api.scheme != "https" or not api.hostname or api.username or api.password:
        raise ConfigError("api_url must be a plain https:// address")
    local = urllib.parse.urlsplit(str(cfg["local_url"]))
    if local.scheme not in ("http", "https") or not local.hostname or local.username or local.password:
        raise ConfigError("local_url must be an http:// or https:// address")
    if local.scheme == "http" and local.hostname.lower() not in LOOPBACK:
        raise ConfigError("local_url on another computer must use https://")


def load_config(root: str | Path = ".", env: dict | None = None, home: str | Path | None = None) -> dict:
    """Defaults, then the user's own file, then the project's file (allowed keys only), plus the key from the environment.

    The returned dict also has "source" (the files used), "ignored" (project lines that were refused, with the
    reason), "api_key" (or None), "key_in_file", and "custom_api_url" (True when the key would go anywhere but
    Anthropic's official address)."""
    env = os.environ if env is None else env
    cfg = dict(DEFAULTS)
    used, ignored = [], []
    user_file, project_file = config_paths(root, home)
    same = user_file.is_file() and project_file.is_file() and user_file.resolve() == project_file.resolve()
    if user_file.is_file():
        cfg.update(_read(user_file))
        used.append(str(user_file))
    if project_file.is_file() and not same:
        for key, value in _read(project_file).items():
            if key in PROJECT_KEYS:
                cfg[key] = value
            elif key == "redact" and value is True:
                cfg[key] = True
            elif key == "redact":
                ignored.append("redact: a project file cannot switch redaction off")
            elif key in DEFAULTS or key == "api_key":
                ignored.append(f"{key}: only your own file ({user_file}) may set this")
            else:
                ignored.append(f"{key}: unknown setting")
        used.append(str(project_file))
    unknown = [k for k in cfg if k not in DEFAULTS and k != "api_key"]
    for k in unknown:
        ignored.append(f"{k}: unknown setting")
        del cfg[k]
    _validate(cfg)
    cfg["source"] = ", ".join(used) or None
    cfg["ignored"] = ignored
    cfg["key_in_file"] = bool(cfg.get("api_key"))
    cfg["api_key"] = env.get(cfg["api_key_env"]) or cfg.get("api_key") or None
    cfg["custom_api_url"] = cfg["api_url"] != OFFICIAL_API_URL
    return cfg


def is_local(cfg: dict) -> bool:
    """True only when the configured model runs on this computer."""
    return cfg.get("provider") == "ollama" and _host(cfg.get("local_url")) in LOOPBACK


def destination(cfg: dict) -> str:
    """Where a prompt would be sent, or "" when no model is configured."""
    return {"claude": str(cfg.get("api_url", "")), "ollama": str(cfg.get("local_url", ""))}.get(cfg.get("provider"), "")


def is_cloud(cfg: dict) -> bool:
    """True when a prompt would leave this computer: Claude, or an "ollama" address that is not localhost."""
    return cfg.get("provider") == "claude" or (cfg.get("provider") == "ollama" and not is_local(cfg))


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
