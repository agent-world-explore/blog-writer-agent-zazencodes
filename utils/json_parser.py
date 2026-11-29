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
    parts = []
    index = 0
    while index < len(text):
        char = text[index]
        if char in ("\"", "'"):
            quote = char
            parts.append('"')
            index += 1
            while index < len(text):
                char = text[index]
                if char == "\\" and index + 1 < len(text):
                    following = text[index + 1]
                    if quote == "'" and following == "'":
                        parts.append("'")
                    else:
                        parts.append(text[index:index + 2])
                    index += 2
                elif char == quote:
                    parts.append('"')
                    index += 1
                    break
                else:
                    parts.append('\\"' if quote == "'" and char == '"' else char)
                    index += 1
        elif text.startswith("//", index):
            end = text.find("\n", index + 2)
            index = len(text) if end == -1 else end
        elif text.startswith("/*", index):
            end = text.find("*/", index + 2)
            if end == -1:
                parts.append(text[index:])
                break
            parts.append(" ")
            index = end + 2
        elif char == ",":
            # Mark commas outside strings; comments may occur before the closer.
            parts.append(None)
            index += 1
        else:
            parts.append(char)
            index += 1

    following = ""
    for index in range(len(parts) - 1, -1, -1):
        part = parts[index]
        if part is None:
            parts[index] = "" if following in ("}", "]") else ","
            following = ","
        elif part.strip():
            following = part.lstrip()[0]
    return "".join(parts)


def safe_json_parse(text: str, default: Any = None) -> Any:
    """Parse JSON with a guaranteed fallback."""
    result = extract_json(text)
    return result if result is not None else default
