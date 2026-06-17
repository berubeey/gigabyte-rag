"""
Top-level RAG pipeline: retrieve → build context → stream generation.
"""
import os
from typing import Generator

from src.generator import generate_stream
from src.metrics import MetricsTracker
from src.retriever import retrieve


def ask_with_metrics(
    question: str,
    top_k: int | None = None,
) -> tuple[Generator[str, None, None], MetricsTracker, list[str]]:
    """
    Returns (token_generator, tracker, retrieved_chunks).
    Exhaust the generator first; metrics are live-updated as tokens arrive.
    """
    if top_k is None:
        top_k = int(os.getenv("TOP_K", 3))

    chunks = retrieve(question, top_k=top_k)
    context = "\n\n".join(chunks)

    tracker = MetricsTracker()
    first_token_seen = [False]

    def _stream() -> Generator[str, None, None]:
        tracker.start()
        for token in generate_stream(context, question):
            if not first_token_seen[0]:
                tracker.record_first_token()
                first_token_seen[0] = True
            tracker.record_token()
            yield token

    return _stream(), tracker, chunks
