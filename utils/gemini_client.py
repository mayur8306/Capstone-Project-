"""Centralized Google Gemini API client using the official google-genai SDK."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import streamlit as st
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

DEFAULT_MODEL = "gemini-3.5-flash-lite"
PLACEHOLDER_KEY = "YOUR_API_KEY"
ENV_FILE_PATH = Path(__file__).resolve().parent.parent / ".env"


class GeminiClientError(Exception):
    """User-friendly exception raised when a Gemini API call cannot be completed."""


def _read_env_file() -> dict[str, str]:
    """Read key-value pairs from the project's .env file without extra dependencies."""
    values: dict[str, str] = {}
    if not ENV_FILE_PATH.is_file():
        return values

    try:
        for raw_line in ENV_FILE_PATH.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                values[key] = val
    except OSError:
        pass
    return values


def get_gemini_config() -> tuple[str, str]:
    """Read Gemini API key and model name from .env, environment variables, or Streamlit secrets."""
    env_values = _read_env_file()

    api_key = env_values.get("GEMINI_API_KEY", "").strip() or os.environ.get("GEMINI_API_KEY", "").strip()
    model_name = env_values.get("GEMINI_MODEL", "").strip() or os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL

    try:
        if (not api_key or api_key == PLACEHOLDER_KEY) and "GEMINI_API_KEY" in st.secrets:
            secret_key = str(st.secrets["GEMINI_API_KEY"]).strip()
            if secret_key:
                api_key = secret_key
        if model_name == DEFAULT_MODEL and "GEMINI_MODEL" in st.secrets:
            configured_model = str(st.secrets["GEMINI_MODEL"]).strip()
            if configured_model and configured_model != "YOUR_AVAILABLE_FLASH_MODEL_ID":
                model_name = configured_model
    except Exception:
        # Streamlit secrets file may be missing or unreadable outside Streamlit runtime.
        pass

    return api_key, model_name


def is_api_configured() -> bool:
    """Return True if a non-placeholder Gemini API key is configured."""
    api_key, _ = get_gemini_config()
    return bool(api_key and api_key != PLACEHOLDER_KEY)


def _create_client() -> tuple[genai.Client, str]:
    """Create a configured google-genai Client and return (client, model_name)."""
    api_key, model_name = get_gemini_config()
    if not api_key or api_key == PLACEHOLDER_KEY:
        raise GeminiClientError(
            "Gemini API key is not configured. Please add your valid `GEMINI_API_KEY` "
            "to `.env` (or `.streamlit/secrets.toml`) and restart the app."
        )
    return genai.Client(api_key=api_key), model_name


def _map_api_error(exc: Exception) -> GeminiClientError:
    """Translate low-level SDK/network exceptions into friendly student-facing messages."""
    if isinstance(exc, GeminiClientError):
        return exc

    if isinstance(exc, genai_errors.APIError):
        status_code = getattr(exc, "code", None)
        message_lower = str(exc).lower()
        if status_code in (401, 403) or "api key" in message_lower or "permission" in message_lower:
            return GeminiClientError(
                "Authentication failed. Please check that your `GEMINI_API_KEY` in "
                "`.streamlit/secrets.toml` is valid and active."
            )
        if status_code == 429 or "quota" in message_lower or "rate" in message_lower or "resource_exhausted" in message_lower:
            return GeminiClientError(
                "The AI service is temporarily busy (rate limit or quota reached). "
                "Please wait a moment and try again."
            )
        if status_code == 404 or "not found" in message_lower:
            return GeminiClientError(
                "The configured Gemini model was not found or is no longer available. "
                "Please check `GEMINI_MODEL` in `.env` (or `.streamlit/secrets.toml`)."
            )
        return GeminiClientError(
            "The AI service returned an unexpected error. Please try again in a moment."
        )

    if isinstance(exc, (ConnectionError, TimeoutError, OSError)):
        return GeminiClientError(
            "Unable to reach the Gemini API. Please check your internet connection and try again."
        )

    return GeminiClientError(
        "Something went wrong while generating the AI response. Please try again."
    )


def generate_text(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float = 0.7,
) -> str:
    """Generate a plain-text/markdown response from Gemini."""
    if not prompt or not prompt.strip():
        raise GeminiClientError("Please enter a valid prompt before submitting.")

    client, model_name = _create_client()
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction,
    )

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=config,
        )
    except Exception as exc:
        raise _map_api_error(exc) from exc

    text = (getattr(response, "text", None) or "").strip()
    if not text:
        raise GeminiClientError(
            "The AI returned an empty response. Please try rephrasing your request."
        )
    return text


def generate_chat_response(
    messages: list[dict[str, str]],
    system_instruction: str | None = None,
    temperature: float = 0.7,
) -> str:
    """Generate a contextual chat response using full conversation history."""
    if not messages:
        raise GeminiClientError("Cannot generate a response for an empty conversation.")

    client, model_name = _create_client()
    contents: list[types.Content] = []
    for msg in messages:
        role = "model" if msg.get("role") == "assistant" else "user"
        text = (msg.get("content") or "").strip()
        if text:
            contents.append(
                types.Content(role=role, parts=[types.Part.from_text(text=text)])
            )

    if not contents:
        raise GeminiClientError("Please enter a message before sending.")

    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction,
    )

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )
    except Exception as exc:
        raise _map_api_error(exc) from exc

    text = (getattr(response, "text", None) or "").strip()
    if not text:
        raise GeminiClientError(
            "The AI returned an empty response. Please try asking your question again."
        )
    return text


def _strip_json_fences(raw_text: str) -> str:
    """Remove optional ```json ... ``` markdown wrappers from a JSON string."""
    cleaned = raw_text.strip()
    fence_match = re.match(r"^```(?:json)?\s*\n?(.*?)\n?```$", cleaned, re.DOTALL | re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


def generate_json(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float = 0.4,
) -> Any:
    """Generate and parse a structured JSON response from Gemini."""
    if not prompt or not prompt.strip():
        raise GeminiClientError("Please enter a valid prompt before submitting.")

    client, model_name = _create_client()
    config = types.GenerateContentConfig(
        temperature=temperature,
        system_instruction=system_instruction,
        response_mime_type="application/json",
    )

    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=config,
        )
    except Exception as exc:
        raise _map_api_error(exc) from exc

    raw_text = (getattr(response, "text", None) or "").strip()
    if not raw_text:
        raise GeminiClientError(
            "The AI returned an empty response. Please try again."
        )

    try:
        return json.loads(_strip_json_fences(raw_text))
    except json.JSONDecodeError as exc:
        raise GeminiClientError(
            "The AI response could not be formatted properly. Please try generating again."
        ) from exc
