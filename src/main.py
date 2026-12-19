"""CLI entry point for the Policy Assistant."""

import sys

from src.orchestrator import run


def _format_checker(verdict: dict) -> str:
    """Format Checker verdict and per-statement results."""
    lines = [f"Verdict: {verdict.get('verdict', 'FAIL')}"]
    for stmt in verdict.get("statements", []):
        if stmt.get("supported"):
            lines.append(f"  ✔ {stmt.get('text', '')}")
        else:
            reason = stmt.get("reason", "Unsupported")
            lines.append(f"  ✘ {stmt.get('text', '')} ({reason})")
    feedback = verdict.get("feedback", "")
    if feedback:
        lines.append(f"Feedback: {feedback}")
    return "\n".join(lines)


def display_result(question: str, result: dict) -> None:
    """Print the full RAG trace, agent conversation, and final answer."""
    print("=== QUESTION ===")
    print(question)
    print()

    print("=== RETRIEVED CHUNKS ===")
    for chunk in result["chunks"]:
        preview = chunk["text"][:120].replace("\n", " ")
        print(
            f"[Page {chunk['page']} | Section {chunk['section']} | "
            f"distance={chunk['distance']:.4f}] {preview}..."
        )
    print()

    print("=== AGENT CONVERSATION ===")
    for speaker, content in result["transcript"]:
        print(f"[{speaker}]")
        if isinstance(content, dict):
            print(_format_checker(content))
        else:
            print(content)
        print()

    print("=== FINAL ANSWER ===")
    print(result["final_answer"])
    sources_str = ", ".join(result["sources"]) if result["sources"] else "None"
    print(f"Sources: {sources_str}")
    print(f"Status: {result['status']}")
    if result["status"] == "UNVERIFIED":
        print("Warning: The answer could not be fully verified against the retrieved excerpts.")


def main() -> None:
    """Run with a CLI argument question or enter interactive loop."""
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:]).strip()
        if question:
            display_result(question, run(question))
        return

    print("Policy Assistant (type 'exit' to quit)")
    while True:
        try:
            question = input("\nQuestion: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            continue
        if question.lower() == "exit":
            break
        display_result(question, run(question))


if __name__ == "__main__":
    main()
