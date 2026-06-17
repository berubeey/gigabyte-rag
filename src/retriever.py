"""
Retrieves the top-k most relevant spec chunks for a given query.
Keeps the FAISS index in module-level memory after the first load.
"""
from src.embedder import embed_query
from src.vector_store import load_index, search

_index = None
_chunks: list[dict] | None = None


def _ensure_loaded() -> None:
    global _index, _chunks
    if _index is None:
        _index, _chunks = load_index()


def retrieve(query: str, top_k: int = 3) -> list[str]:
    _ensure_loaded()
    query_vec = embed_query(query)
    _, indices = search(_index, query_vec, top_k)
    return [_chunks[i]["text"] for i in indices if i < len(_chunks)]
