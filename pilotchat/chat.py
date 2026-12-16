"""PilotChat answer pipeline."""

from __future__ import annotations

from agent.llm_client import get_llm


def answer_question(question: str, chunks: list[dict], history: list[dict],
                    latest_test_output: str = "") -> tuple[str, list[str]]:
    """Build a grounded prompt, call the LLM, and return answer plus source names."""
    from pilotchat.retriever import retrieve

    relevant = retrieve(chunks, question, top_k=5)
    context = "\n\n".join(
        f"### {chunk['file']}::{chunk['name']}\n{chunk['text']}"
        for chunk in relevant
    )
    history_text = "\n".join(
        f"{item['role'].title()}: {item['content']}"
        for item in history[-8:]
    )
    prompt = f"""
Use only the company code context below. Explain bugs clearly and suggest safe Python fixes.
Do not expose secrets or invent files.

Recent chat:
{history_text or "No prior messages."}

Latest failing test output:
{latest_test_output[:5000] or "No recent failure."}

Relevant code:
{context or "No relevant code indexed."}

Question:
{question}
"""
    try:
        llm = get_llm()
        answer = llm.generate_with_retry(
            "You are PilotChat, a company-private software engineering assistant.",
            prompt,
        )
    except Exception as exc:
        answer = get_llm("mock").generate(
            "You are PilotChat, a company-private software engineering assistant.",
            prompt,
        )
        answer = f"{answer}\n\n_Offline fallback used because the configured AI provider was unavailable: {type(exc).__name__}_"
    sources = list(dict.fromkeys(chunk["file"] for chunk in relevant))
    return answer, sources
