"""Robust JSON parser for LLM outputs with fallbacks."""
import re
import json
from typing import Any, Optional


def extract_json(text: str) -> Optional[dict]:
    """
    Extract a JSON object from LLM output.
    Handles markdown fences, trailing commas, and partial JSON.
    """
    if not text or not text.strip():
        return None

    text = text.strip()

    # 1. Try raw parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 2. Try extracting from markdown code fences
    patterns = [
        r"```(?:json)?\s*(\{.*?\})\s*```",           # ```json { ... }
        r"```(?:json)?\s*(\[.*?\])\s*```",           # ```json [ ... ]
        r"`(\{.*?\})`",                               # inline `{...}`
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

    # 3. Try finding the first { ... } or [ ... ] block
    for pattern in [r"(\{.*\})", r"(\[.*\])"]:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

    # 4. Try fixing common LLM JSON errors
    fixed = _fix_common_json_errors(text)
    try:
        return json.loads(fixed)
    except json.JSONDecodeError:
        pass

    return None


def _fix_common_json_errors(text: str) -> str:
    """Fix common JSON mistakes made by LLMs."""
    # Remove trailing commas before } or ]
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    # Replace single quotes with double quotes (carefully)
    text = re.sub(r"(?<!\\)'", '"', text)
    # Remove comments
    text = re.sub(r"//.*?\n", "\n", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return text


def safe_json_parse(text: str, default: Any = None) -> Any:
    """Parse JSON with a guaranteed fallback."""
    result = extract_json(text)
    return result if result is not None else default
