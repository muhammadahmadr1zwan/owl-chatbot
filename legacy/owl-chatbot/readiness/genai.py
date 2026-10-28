"""
Purdue GenAI Studio connection for the readiness checker.

Reuses the configuration and helpers from the checker/reviewer handoff
experiment (experiments/assignment_readiness_handoff.py): same base URL,
same .env loading, same /api/models discovery and preferred checker list.

Configuration (server side only, never sent to the browser):
  GENAI_API_KEY   required. Put it in the gitignored .env at the repo root.
  CHECKER_MODEL   optional. Must be an ID returned by /api/models for this key.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

from openai import APIConnectionError, APITimeoutError, OpenAI

# Package lives in legacy/owl-chatbot/readiness; experiments and .env stay at the repo root.
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experiments"))

import assignment_readiness_handoff as handoff  # noqa: E402

BASE_URL = handoff.BASE_URL
PREFERRED_CHECKER_MODELS = handoff.PREFERRED_CHECKER_MODELS
# A normal call here takes 5-30 s, but some requests stall on the server until they time out.
# A shorter timeout plus one retry recovers from those faster than one long wait.
CHAT_TIMEOUT_SECONDS = 75
ATTEMPTS = 2


class ConfigError(RuntimeError):
    """Missing or unusable configuration. Message is safe to show users."""


class ConnectionFailure(RuntimeError):
    """The GenAI service could not be reached or rejected the request."""


def api_key() -> str:
    handoff.load_local_env(handoff.ENV_PATH)
    key = os.environ.get("GENAI_API_KEY", "").strip()
    if not key:
        raise ConfigError(
            "GENAI_API_KEY is not set. Add a line GENAI_API_KEY=<your key> to the "
            ".env file in the repository root (it is gitignored), then restart the app. "
            "Create the key in Purdue GenAI Studio under Settings > Account > API Keys."
        )
    return key


def choose_checker_model(key: str) -> str:
    """CHECKER_MODEL if set and accessible, else the first preferred checker the account has."""
    try:
        available = handoff.list_accessible_model_ids(key)
    except Exception as exc:  # urllib errors, HTTP errors, bad payloads
        raise ConnectionFailure(_safe(exc, key)) from exc
    override = os.environ.get("CHECKER_MODEL", "").strip()
    if override:
        if override not in available:
            raise ConfigError(f"CHECKER_MODEL={override!r} is not in this account's /api/models list.")
        return override
    for model_id in PREFERRED_CHECKER_MODELS:
        if model_id in available:
            return model_id
    raise ConfigError(
        "None of the preferred checker models are available to this key: "
        + ", ".join(PREFERRED_CHECKER_MODELS)
        + ". Set CHECKER_MODEL in .env to an ID from /api/models."
    )


class Checker:
    """Thin wrapper so the pipeline can be tested with a fake client."""

    def __init__(self, model_id: str, key: str):
        self.model_id = model_id
        self._key = key
        self._client = OpenAI(base_url=BASE_URL, api_key=key, timeout=CHAT_TIMEOUT_SECONDS, max_retries=0)

    def complete(self, messages: list[dict], max_tokens: int = 2500) -> tuple[str, float]:
        started = time.perf_counter()
        for attempt in range(ATTEMPTS):
            try:
                response = self._client.chat.completions.create(
                    model=self.model_id, messages=messages, temperature=0.0, max_tokens=max_tokens
                )
                break
            except (APITimeoutError, APIConnectionError) as exc:
                if attempt == ATTEMPTS - 1:
                    raise ConnectionFailure(
                        f"no response after {ATTEMPTS} attempts of {CHAT_TIMEOUT_SECONDS} s ({type(exc).__name__})"
                    ) from exc
            except Exception as exc:
                raise ConnectionFailure(_safe(exc, self._key)) from exc
        elapsed = time.perf_counter() - started
        content = response.choices[0].message.content if response.choices else ""
        return content or "", elapsed


def connect() -> Checker:
    key = api_key()
    return Checker(choose_checker_model(key), key)


def _safe(exc: Exception, key: str) -> str:
    return handoff.redact(f"{type(exc).__name__}: {exc}", key)[:400]
