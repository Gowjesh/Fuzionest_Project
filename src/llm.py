"""LLM wrapper module. Swap providers (Groq, Gemini, Ollama) by editing only this file."""

import os
import time
from dotenv import load_dotenv
from groq import APIConnectionError, APIStatusError, Groq, RateLimitError

from src.config import LLM_MODEL

load_dotenv()

_client = None


def _get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not set in .env or environment.")
        _client = Groq(api_key=api_key)
    return _client


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0) -> str:
    """Call the configured LLM and return plain text, retrying up to 3 times on transient errors."""
    client = _get_client()
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            response = client.chat.completions.create(
                model=LLM_MODEL,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response.choices[0].message.content or ""
        except (RateLimitError, APIConnectionError, APIStatusError) as exc:
            if attempt == max_attempts:
                raise
            time.sleep(2 * attempt)
    return ""
