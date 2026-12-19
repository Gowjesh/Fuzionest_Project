"""Agent 1 (Answerer): answers questions using only the retrieved policy chunks."""

from src.config import TEMPERATURE
from src.llm import call_llm

SYSTEM_PROMPT = """You are a helpful HR policy assistant. Answer the user's question using ONLY the
provided policy excerpts. Rules:
1. Use no outside knowledge and make no assumptions beyond the excerpts.
2. Cite the source after every factual statement, in the form [Page N] or
   [Page N, Section X].
3. Keep the answer short and factual: plain sentences or a short list.
4. If the excerpts do not contain the answer, reply with exactly: NOT_FOUND
5. If reviewer feedback is provided, revise your previous answer: remove or
   correct every statement the reviewer flagged, and keep the supported ones.
   Do not add new unsupported claims."""


def format_chunks(chunks: list[dict]) -> str:
    """Format retrieved chunks with page and section headers."""
    parts = []
    for chunk in chunks:
        parts.append(f"[Page {chunk['page']} | Section {chunk['section']}]\n{chunk['text']}")
    return "\n\n".join(parts)


def answer(
    question: str,
    chunks: list[dict],
    feedback: str | None = None,
    previous_answer: str | None = None,
) -> str:
    """Generate or revise an answer grounded in the provided chunks."""
    excerpts = format_chunks(chunks)
    user_prompt = f"Question: {question}\n\nPolicy excerpts:\n{excerpts}"
    if feedback is not None and previous_answer is not None:
        user_prompt += (
            f"\n\nPrevious answer:\n{previous_answer}\n\n"
            f"Reviewer feedback:\n{feedback}\n\n"
            "Please revise the answer following the reviewer feedback."
        )
    return call_llm(SYSTEM_PROMPT, user_prompt, temperature=TEMPERATURE).strip()
