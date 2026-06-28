"""Thin, defensive Ollama client.

Responsibilities:
  * detect whether Ollama is running and which models are installed (/api/tags)
  * resolve a requested model to the best installed match
  * generate_json(): call /api/generate, then aggressively coerce the output
    into a JSON object (strip fences, extract balanced braces, repair, retry once)
  * never raise for "AI gave bad output" — raise OllamaError only when Ollama
    itself is unreachable so the pipeline can degrade gracefully.

This module has no dependency on the rest of the app.
"""
from __future__ import annotations

import json
import re
from typing import Any, Optional

import httpx

from . import config


class OllamaError(RuntimeError):
    """Raised when Ollama is unreachable / not running."""


# --------------------------------------------------------------------------
# Detection / model resolution
# --------------------------------------------------------------------------
def list_models() -> list[str]:
    """Return installed model tags. Raises OllamaError if Ollama is down."""
    try:
        resp = httpx.get(f"{config.OLLAMA_HOST}/api/tags", timeout=5.0)
        resp.raise_for_status()
    except Exception as exc:  # connection refused, timeout, etc.
        raise OllamaError(str(exc)) from exc
    data = resp.json()
    models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
    return models


def is_running() -> bool:
    try:
        list_models()
        return True
    except OllamaError:
        return False


def status() -> dict[str, Any]:
    """Best-effort status for GET /api/ollama (never raises)."""
    try:
        models = list_models()
        running = True
    except OllamaError:
        models, running = [], False
    return {"running": running, "models": models, "default": config.DEFAULT_MODEL}


def _base_name(tag: str) -> str:
    """`llama3.2:latest` -> `llama3.2`."""
    return tag.split(":", 1)[0].strip().lower()


def resolve_model(requested: Optional[str], installed: Optional[list[str]] = None) -> str:
    """Resolve a *preferred* model to the best installed tag.

    Order of preference:
      1. exact tag match
      2. requested base name matches an installed base name
      3. config.MODEL_PREFERENCE order
      4. first installed model
    If nothing is installed, echo the requested (or default) name.
    """
    if installed is None:
        try:
            installed = list_models()
        except OllamaError:
            installed = []

    if not installed:
        return requested or config.DEFAULT_MODEL

    if requested:
        # exact match
        if requested in installed:
            return requested
        req_base = _base_name(requested)
        for tag in installed:
            if _base_name(tag) == req_base:
                return tag

    # preference ordering
    for pref in config.MODEL_PREFERENCE:
        for tag in installed:
            if _base_name(tag).startswith(pref):
                return tag

    return installed[0]


# --------------------------------------------------------------------------
# JSON-coercion helpers
# --------------------------------------------------------------------------
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def _strip_fences(text: str) -> str:
    m = _FENCE_RE.search(text)
    if m:
        return m.group(1).strip()
    return text.strip()


def _extract_balanced(text: str) -> Optional[str]:
    """Return the first balanced {...} or [...] block, honoring strings."""
    start = None
    opener = closer = ""
    for i, ch in enumerate(text):
        if ch in "{[":
            start = i
            opener = ch
            closer = "}" if ch == "{" else "]"
            break
    if start is None:
        return None

    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return None


def _repair(snippet: str) -> str:
    """Light, best-effort JSON repair for common LLM mistakes."""
    s = snippet
    # Remove trailing commas before } or ]
    s = re.sub(r",(\s*[}\]])", r"\1", s)
    # Replace fancy quotes with plain ones
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    # Balance unclosed braces/brackets at the very end (truncated output)
    open_curly = s.count("{") - s.count("}")
    open_sq = s.count("[") - s.count("]")
    if open_curly > 0:
        s = s + ("}" * open_curly)
    if open_sq > 0:
        s = s + ("]" * open_sq)
    return s


def coerce_json(text: str) -> Optional[Any]:
    """Best-effort: turn raw model text into a Python object, or None."""
    if not text:
        return None
    candidates = []
    cleaned = _strip_fences(text)
    candidates.append(cleaned)
    extracted = _extract_balanced(cleaned)
    if extracted:
        candidates.append(extracted)
        candidates.append(_repair(extracted))
    candidates.append(_repair(cleaned))

    for cand in candidates:
        try:
            return json.loads(cand)
        except Exception:
            continue
    return None


# --------------------------------------------------------------------------
# Generation
# --------------------------------------------------------------------------
def _generate_raw(prompt: str, model: str, *, fmt_json: bool = True) -> str:
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2},
    }
    if fmt_json:
        # Ask Ollama to constrain output to JSON when the model supports it.
        payload["format"] = "json"
    try:
        resp = httpx.post(
            f"{config.OLLAMA_HOST}/api/generate",
            json=payload,
            timeout=config.OLLAMA_TIMEOUT_S,
        )
        resp.raise_for_status()
    except Exception as exc:
        raise OllamaError(str(exc)) from exc
    return resp.json().get("response", "")


def generate_json(
    prompt: str,
    model: str,
    *,
    fallback: Optional[Any] = None,
) -> Any:
    """Generate and parse strict JSON.

    Strategy: call the model (format=json), coerce. On parse failure, retry once
    without the format constraint (some models emit prose around the JSON), then
    coerce again. If still unparseable, return `fallback`.

    Raises OllamaError only when Ollama itself is unreachable.
    """
    # Attempt 1: format=json
    raw = _generate_raw(prompt, model, fmt_json=True)
    obj = coerce_json(raw)
    if obj is not None:
        return obj

    # Attempt 2 (retry): free-form, then aggressively coerce.
    retry_prompt = (
        prompt
        + "\n\nIMPORTANT: Respond with ONLY a single valid JSON object. "
        "No prose, no markdown, no code fences."
    )
    raw2 = _generate_raw(retry_prompt, model, fmt_json=False)
    obj2 = coerce_json(raw2)
    if obj2 is not None:
        return obj2

    return fallback
