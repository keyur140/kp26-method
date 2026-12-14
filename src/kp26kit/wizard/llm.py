# KP26 Method: the shared blueprint of KP26 Research Lab, with the kp26kit reference toolkit
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Talk to an AI model with the standard library only (urllib), and never fake a success (Wizard trap 2).

complete(cfg, system, prompt) returns an LLMResult. If no AI is configured, the key is missing, the network
fails, the service is rate-limited or overloaded, the model declines, or the answer is empty, the result has
ok=False and a plain reason. Callers then print WIZARD_ERROR and fall back to manual mode. Nothing here
ever invents an answer.

Every result carries the SHA-256 of the exact prompt sent and of the answer received, so the Wizard's log can
show later which text produced which code.

Where the key goes: the address comes only from the user's own settings (see config.py), must be https, and
HTTP redirects are refused, so an answer of "go to this other address" can never carry the API key or the
prompt to another host.

`transport` is the function that does the HTTP POST: transport(url, body_bytes, headers, timeout) ->
(status, response_bytes). Tests pass a fake one; the default uses urllib.request.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable

from ..hashing import sha256_bytes
from .config import is_cloud
from .privacy import redact

WIZARD_ERROR = "[WIZARD ERROR: LLM unreachable. Falling back to local manual mode.]"
NO_LLM = "[WIZARD: no AI model is configured. Working in local manual mode.]"
ANTHROPIC_VERSION = "2023-06-01"
FALLBACK_BETA = "server-side-fallback-2026-07-01"

Transport = Callable[[str, bytes, dict, float], tuple[int, bytes]]


@dataclass
class LLMResult:
    ok: bool
    text: str = ""
    error: str = ""
    provider: str = "none"
    model: str = ""
    prompt_sha256: str = ""
    response_sha256: str = ""
    redactions: dict | None = None
    sent_system: str = ""
    sent_prompt: str = ""

    def banner(self) -> str:
        """The line to show the user when this call did not work."""
        if self.ok:
            return ""
        if self.provider == "none":
            return NO_LLM
        return f"{WIZARD_ERROR}\n  reason: {self.error}"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: the request carries a key and a prompt meant for one address only."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def no_redirect_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(_NoRedirect)


def urllib_transport(url: str, body: bytes, headers: dict, timeout: float) -> tuple[int, bytes]:
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with no_redirect_opener().open(req, timeout=timeout) as resp:  # noqa: S310 (address from the user's own config)
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def _http_reason(status: int, body: bytes) -> str:
    known = {400: "the request was rejected (check the model name in wizard_config.json)",
             401: "the API key was not accepted", 403: "the API key is not allowed to do this",
             301: "the service tried to redirect the request; redirects are refused",
             302: "the service tried to redirect the request; redirects are refused",
             307: "the service tried to redirect the request; redirects are refused",
             308: "the service tried to redirect the request; redirects are refused",
             404: "model or address not found", 413: "the prompt is too large",
             429: "rate limit reached; wait and try again", 500: "the AI service had an internal error",
             529: "the AI service is overloaded; try again later"}
    detail = ""
    try:
        err = json.loads(body.decode("utf-8")).get("error")
        detail = err.get("message", "") if isinstance(err, dict) else str(err or "")
    except (ValueError, AttributeError, UnicodeDecodeError):
        pass
    reason = known.get(status, "unexpected answer from the AI service")
    return f"HTTP {status}: {reason}" + (f" ({detail[:200]})" if detail else "")


def _claude(cfg: dict, system: str, prompt: str, transport: Transport) -> tuple[bool, str]:
    if not cfg.get("api_key"):
        return False, f"no API key: set the {cfg['api_key_env']} environment variable"
    if not str(cfg.get("api_url", "")).lower().startswith("https://"):
        return False, "api_url is not an https:// address; the key was not sent"
    payload = {"model": cfg["model"], "max_tokens": int(cfg["max_tokens"]), "system": system,
               "messages": [{"role": "user", "content": prompt}]}
    headers = {"content-type": "application/json", "x-api-key": cfg["api_key"],
               "anthropic-version": ANTHROPIC_VERSION}
    if cfg.get("effort"):
        payload["output_config"] = {"effort": cfg["effort"]}
    if cfg.get("fallbacks"):
        payload["fallbacks"] = cfg["fallbacks"]
        headers["anthropic-beta"] = FALLBACK_BETA
    status, body = transport(cfg["api_url"], json.dumps(payload).encode("utf-8"), headers, float(cfg["timeout"]))
    if status != 200:
        return False, _http_reason(status, body)
    data = json.loads(body.decode("utf-8"))
    if data.get("stop_reason") == "refusal":
        return False, "the model declined this request"
    text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
    if data.get("stop_reason") == "max_tokens":
        return False, "the answer was cut off at max_tokens; raise max_tokens in wizard_config.json"
    return (True, text) if text.strip() else (False, "the model returned an empty answer")


def _ollama(cfg: dict, system: str, prompt: str, transport: Transport) -> tuple[bool, str]:
    # Deterministic settings, as in MEWS: temperature 0, top_k 1, fixed seed.
    payload = {"model": cfg["local_model"], "system": system, "prompt": prompt, "stream": False,
               "options": {"temperature": 0, "top_k": 1, "seed": int(cfg["local_seed"])}}
    status, body = transport(cfg["local_url"], json.dumps(payload).encode("utf-8"),
                             {"content-type": "application/json"}, float(cfg["timeout"]))
    if status != 200:
        return False, _http_reason(status, body)
    text = json.loads(body.decode("utf-8")).get("response", "")
    return (True, text) if text.strip() else (False, "the local model returned an empty answer")


def complete(cfg: dict, system: str, prompt: str, transport: Transport | None = None) -> LLMResult:
    """Send one prompt. Prompts that leave this computer are redacted first, unless the user's own settings
    switched redaction off (a project's file cannot)."""
    provider = cfg.get("provider", "none")
    model = cfg.get("model") if provider == "claude" else cfg.get("local_model") if provider == "ollama" else ""
    res = LLMResult(ok=False, provider=provider, model=model or "")
    if provider == "none":
        res.error = "no AI model is configured (provider is \"none\")"
        return res
    if provider not in ("claude", "ollama"):
        res.error = f"unknown provider {provider!r}"
        return res
    if is_cloud(cfg) and cfg.get("redact", True):
        prompt, counts = redact(prompt)
        res.redactions = counts
    res.sent_system, res.sent_prompt = system, prompt
    res.prompt_sha256 = sha256_bytes((system + "\n\n" + prompt).encode("utf-8"))
    try:
        ok, text = (_claude if provider == "claude" else _ollama)(cfg, system, prompt, transport or urllib_transport)
    except (OSError, ValueError, KeyError, TypeError) as e:  # URLError and timeouts are OSError
        ok, text = False, f"{type(e).__name__}: {e}"
    if ok:
        res.ok, res.text = True, text
        res.response_sha256 = sha256_bytes(text.encode("utf-8"))
    else:
        res.error = text
    return res
