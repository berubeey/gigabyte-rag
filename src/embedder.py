"""
Thin wrapper around sentence-transformers for multilingual embedding.
Model runs on CPU so it never competes with the LLM for VRAM.
"""
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print(f"Loading embedding model ({MODEL_NAME})...")
        _model = SentenceTransformer(MODEL_NAME)
        print("Embedding model ready.")
    return _model


def embed(texts: list[str]) -> np.ndarray:
    return get_model().encode(texts, normalize_embeddings=True, show_progress_bar=False)


def embed_query(query: str) -> np.ndarray:
    return embed([query])[0]
