"""
Runs all test questions through the RAG pipeline and prints a performance report.
Usage: python eval/benchmark.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from eval.test_questions import expected_keywords, test_questions
from src.rag_pipeline import ask_with_metrics


def run_benchmark(questions: list[str] | None = None) -> list[dict]:
    if questions is None:
        questions = test_questions

    results: list[dict] = []
    print(f"Running benchmark — {len(questions)} questions\n{'─' * 60}")

    for i, question in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {question}")

        gen, tracker, chunks = ask_with_metrics(question)
        tokens: list[str] = []
        for token in gen:
            tokens.append(token)

        answer = "".join(tokens)
        keywords = expected_keywords.get(question, [])
        hits = sum(1 for kw in keywords if kw.lower() in answer.lower())
        accuracy = hits / len(keywords) if keywords else None

        results.append({
            "question": question,
            "answer": answer,
            "ttft": tracker.ttft,
            "tps": tracker.tps,
            "tokens": tracker.token_count,
            "accuracy": accuracy,
            "hits": hits,
            "total_keywords": len(keywords),
        })

        acc_str = f"{accuracy:.0%}" if accuracy is not None else "N/A"
        print(f"  TTFT={tracker.ttft:.3f}s  TPS={tracker.tps:.1f}  Acc={acc_str}")
        print(f"  → {answer.strip()[:120]}...\n")

    return results


def print_report(results: list[dict]) -> None:
    print("\n" + "=" * 70)
    print("BENCHMARK REPORT — GIGABYTE AORUS MASTER 16 AM6H RAG System")
    print("=" * 70)

    avg_ttft = sum(r["ttft"] for r in results) / len(results)
    avg_tps = sum(r["tps"] for r in results) / len(results)
    scored = [r for r in results if r["accuracy"] is not None]
    avg_acc = sum(r["accuracy"] for r in scored) / len(scored) if scored else 0.0

    ttft_ok = "✅" if avg_ttft < 2.0 else "❌"
    tps_ok  = "✅" if avg_tps  > 10.0 else "❌"

    print(f"\nPerformance Metrics")
    print(f"  Avg TTFT : {avg_ttft:.3f}s  (target < 2.0s)  {ttft_ok}")
    print(f"  Avg TPS  : {avg_tps:.1f} tok/s  (target > 10)  {tps_ok}")
    print(f"\nAnswer Quality")
    print(f"  Keyword accuracy : {avg_acc:.0%} (over {len(scored)} scored questions)")

    print(f"\n{'Question':<48} {'TTFT':>7} {'TPS':>7} {'Acc':>6}")
    print("─" * 72)
    for r in results:
        acc_str = f"{r['accuracy']:.0%}" if r["accuracy"] is not None else "N/A"
        q = r["question"][:46] + ".." if len(r["question"]) > 46 else r["question"]
        print(f"{q:<48} {r['ttft']:>6.3f}s {r['tps']:>6.1f} {acc_str:>6}")


if __name__ == "__main__":
    results = run_benchmark()
    print_report(results)
