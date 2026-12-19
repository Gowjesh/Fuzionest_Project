"""Agent 2 (Checker): verifies every statement in the answer against the retrieved chunks."""

import json
import re

from src.answerer import format_chunks
from src.config import TEMPERATURE
from src.llm import call_llm

SYSTEM_PROMPT = """You are a strict compliance auditor. You are given a policy excerpt set and an
answer. Split the answer into individual factual statements. For each
statement decide whether it is fully supported by the excerpts. A statement is
UNSUPPORTED if it adds a number, condition, exception or fact that the excerpts
do not state, or if the cited page does not contain it. Be strict. Respond with
JSON only, no markdown, using this schema:
{
  "verdict": "PASS" or "FAIL",
  "statements": [
    {"text": "...", "supported": true, "evidence": "Page 2"},
    {"text": "...", "supported": false, "reason": "..."}
  ],
  "feedback": "Specific instructions on what to remove or correct. Empty if PASS."
}
verdict is PASS only if every statement is supported."""


def _parse_checker_json(raw: str) -> dict | None:
    """Parse JSON from raw LLM output, stripping markdown fences if needed."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        cleaned = re.sub(r"```(?:json)?\s*", "", raw).replace("```", "").strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                return None
    return None


def check(answer_text: str, chunks: list[dict]) -> dict:
    """Check answer_text against chunks and return structured verdict dict."""
    excerpts = format_chunks(chunks)
    user_prompt = f"Policy excerpts:\n{excerpts}\n\nAnswer to verify:\n{answer_text}"

    parsed = None
    for _ in range(2):
        raw = call_llm(SYSTEM_PROMPT, user_prompt, temperature=TEMPERATURE)
        parsed = _parse_checker_json(raw)
        if parsed is not None:
            break

    if parsed is None:
        return {
            "verdict": "FAIL",
            "statements": [],
            "feedback": "Checker output was not valid JSON.",
        }

    statements = parsed.get("statements", [])
    if any(not stmt.get("supported", False) for stmt in statements):
        parsed["verdict"] = "FAIL"

    return parsed
