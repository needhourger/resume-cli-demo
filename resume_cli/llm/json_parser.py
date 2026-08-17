import json
import re
from typing import Any

from resume_cli.utils.exceptions import JSONParseError


def extract_json_str(raw_text: str) -> str:
    """Extract raw JSON string from potential markdown code blocks or surrounding text."""
    if not raw_text:
        return ""

    text = raw_text.strip()

    # 1. Match ```json ... ``` or ``` ... ```
    md_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if md_match:
        text = md_match.group(1).strip()

    # 2. If still wrapped or surrounded by text, find outermost { ... }
    brace_start = text.find("{")
    brace_end = text.rfind("}")
    if brace_start != -1 and brace_end != -1 and brace_end > brace_start:
        text = text[brace_start : brace_end + 1]

    return text


def repair_json_string(json_str: str) -> str:
    """Attempt basic repairs on malformed JSON strings (e.g. trailing commas, single quotes)."""
    # Remove trailing commas before closing braces/brackets
    cleaned = re.sub(r",\s*([\}\]])", r"\1", json_str)

    # Replace Python True/False/None with JSON true/false/null if not within string quotes
    # (Basic replacement)
    cleaned = re.sub(r"\bTrue\b", "true", cleaned)
    cleaned = re.sub(r"\bFalse\b", "false", cleaned)
    cleaned = re.sub(r"\bNone\b", "null", cleaned)

    return cleaned


def clean_and_parse_json(raw_text: str) -> dict[str, Any]:
    """Extract, repair, and parse JSON from LLM output.
    
    Args:
        raw_text: Raw output string from LLM.
        
    Returns:
        Parsed dictionary.
        
    Raises:
        JSONParseError: If parsing fails after extraction and repair attempts.
    """
    if not raw_text or not raw_text.strip():
        raise JSONParseError(raw_text or "", "AI 返回内容为空")

    candidate = extract_json_str(raw_text)

    # First attempt: direct json.loads
    try:
        data = json.loads(candidate)
        if isinstance(data, dict):
            return data
        elif isinstance(data, list):
            return {"items": data}
    except json.JSONDecodeError:
        pass

    # Second attempt: after basic repairs
    repaired = repair_json_string(candidate)
    try:
        data = json.loads(repaired)
        if isinstance(data, dict):
            return data
        elif isinstance(data, list):
            return {"items": data}
    except json.JSONDecodeError as err:
        raise JSONParseError(raw_text, f"JSON 语法解析失败: {err!s}")
