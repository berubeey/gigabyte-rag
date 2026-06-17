"""
FAISS-backed vector store with save/load to avoid re-indexing on every run.
"""
import pickle
from pathlib import Path

import faiss
import numpy as np

INDEX_PATH = "data/faiss.index"
CHUNKS_PATH = "data/chunks.pkl"


def build_index(embeddings: np.ndarray, chunks: list[dict]) -> faiss.IndexFlatL2:
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings.astype("float32"))

    Path(INDEX_PATH).parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, INDEX_PATH)
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)

    print(f"Index built: {index.ntotal} vectors (dim={dim}) → {INDEX_PATH}")
    return index


def load_index() -> tuple[faiss.IndexFlatL2, list[dict]]:
    if not Path(INDEX_PATH).exists():
        raise FileNotFoundError(
            f"Index not found at '{INDEX_PATH}'. Run `python main.py` once to build it."
        )
    index = faiss.read_index(INDEX_PATH)
    with open(CHUNKS_PATH, "rb") as f:
        chunks = pickle.load(f)
    return index, chunks


def search(
    index: faiss.IndexFlatL2,
    query_vec: np.ndarray,
    top_k: int = 3,
) -> tuple[np.ndarray, np.ndarray]:
    q = query_vec.astype("float32").reshape(1, -1)
    distances, indices = index.search(q, top_k)
    return distances[0], indices[0]
