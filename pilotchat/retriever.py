"""TF-IDF-style keyword retrieval for PilotChat."""

from __future__ import annotations

import math
import re
from collections import Counter


def _tokens(text: str) -> list[str]:
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]+", text.lower())


def retrieve(chunks: list[dict], query: str, top_k: int = 5) -> list[dict]:
    """Return the top chunks by simple TF-IDF cosine similarity."""
    if not chunks:
        return []
    query_tokens = _tokens(query)
    documents = [_tokens(chunk["text"]) for chunk in chunks]
    df: Counter[str] = Counter()
    for document in documents:
        df.update(set(document))
    n = len(documents)
    idf = {term: math.log((n + 1) / (frequency + 1)) + 1 for term, frequency in df.items()}

    def vector(tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        length = sum((count * idf.get(term, 1.0)) ** 2 for term, count in counts.items())
        norm = math.sqrt(length) if length else 1.0
        return {term: (count * idf.get(term, 1.0)) / norm for term, count in counts.items()}

    query_vector = vector(query_tokens)
    ranked: list[tuple[float, dict]] = []
    for chunk, document in zip(chunks, documents):
        document_vector = vector(document)
        score = sum(query_vector.get(term, 0.0) * weight for term, weight in document_vector.items())
        ranked.append((score, chunk))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in ranked[:top_k] if score >= 0]
