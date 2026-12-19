"""Orchestrator: coordinates retrieval, Answerer, and Checker up to MAX_ROUNDS revisions."""

import re

from src.answerer import answer
from src.checker import check
from src.config import MAX_ROUNDS
from src.retriever import retrieve

NOT_FOUND_MSG = "This is not covered in the policy document."
CITATION_RE = re.compile(r"\[Page\s+(\d+)(?:,\s*Section\s+([^\]]+))?\]", re.IGNORECASE)


def _extract_sources(final_answer: str, chunks: list[dict]) -> list[str]:
    """Extract unique cited pages/sections from final_answer, or fall back to chunk pages."""
    matches = CITATION_RE.findall(final_answer)
    sources: list[str] = []
    seen: set[str] = set()
    for page, section in matches:
        label = f"Page {page}, Section {section.strip()}" if section.strip() else f"Page {page}"
        if label not in seen:
            seen.add(label)
            sources.append(label)

    if not sources:
        for chunk in chunks:
            label = f"Page {chunk['page']}"
            if label not in seen:
                seen.add(label)
                sources.append(label)
    return sources


def run(question: str) -> dict:
    """Run the two-agent RAG pipeline for a single question."""
    result = retrieve(question)
    chunks = result["chunks"]

    if not result["relevant"]:
        return {
            "chunks": chunks,
            "transcript": [],
            "final_answer": NOT_FOUND_MSG,
            "sources": [],
            "status": "NOT_FOUND",
        }

    ans = answer(question, chunks)
    transcript: list[tuple[str, object]] = [("Answerer", ans)]

    if ans.strip() == "NOT_FOUND":
        return {
            "chunks": chunks,
            "transcript": transcript,
            "final_answer": NOT_FOUND_MSG,
            "sources": [],
            "status": "NOT_FOUND",
        }

    status = "UNVERIFIED"
    for round_num in range(1, MAX_ROUNDS + 1):
        verdict = check(ans, chunks)
        transcript.append((f"Checker (Round {round_num}/{MAX_ROUNDS})", verdict))

        if verdict.get("verdict") == "PASS":
            status = "VERIFIED"
            break

        ans = answer(
            question,
            chunks,
            feedback=verdict.get("feedback", ""),
            previous_answer=ans,
        )
        transcript.append((f"Answerer, revised (Round {round_num}/{MAX_ROUNDS})", ans))

        if ans.strip() == "NOT_FOUND":
            status = "NOT_FOUND"
            ans = NOT_FOUND_MSG
            break
    else:
        final_verdict = check(ans, chunks)
        transcript.append(("Checker (Final)", final_verdict))
        status = "VERIFIED" if final_verdict.get("verdict") == "PASS" else "UNVERIFIED"

    sources = [] if status == "NOT_FOUND" else _extract_sources(ans, chunks)
    return {
        "chunks": chunks,
        "transcript": transcript,
        "final_answer": ans,
        "sources": sources,
        "status": status,
    }
