"""
Interactive Q&A interface for the GIGABYTE AORUS MASTER 16 AM6H RAG system.
On first run, auto-builds the vector index from data/specs.json.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def build_index_if_needed() -> None:
    if Path("data/faiss.index").exists():
        return

    print("Vector index not found — building now...\n")
    from src.chunker import chunk_specs, load_specs
    from src.embedder import embed
    from src.scraper import save_specs
    from src.vector_store import build_index

    if not Path("data/specs.json").exists():
        save_specs()

    specs = load_specs()
    chunks = chunk_specs(specs)
    texts = [c["text"] for c in chunks]
    embeddings = embed(texts)
    build_index(embeddings, chunks)
    print(f"\nIndex ready — {len(chunks)} chunks indexed.\n")


def main() -> None:
    print("=" * 60)
    print("  GIGABYTE AORUS MASTER 16 AM6H 規格問答系統")
    print("=" * 60)
    print("  輸入問題後按 Enter；輸入 q 或 quit 離開\n")

    build_index_if_needed()

    from src.rag_pipeline import ask_with_metrics

    while True:
        try:
            question = input("問題: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n再見！")
            break

        if not question:
            continue
        if question.lower() in ("q", "quit", "exit", "bye"):
            print("再見！")
            break

        print("\n回答: ", end="", flush=True)
        gen, tracker, _ = ask_with_metrics(question)

        try:
            for token in gen:
                print(token, end="", flush=True)
        except Exception as e:
            print(f"\n[Error during generation: {e}]")

        print(f"\n\n  [{tracker.report()}]")
        print("─" * 60 + "\n")


if __name__ == "__main__":
    main()
