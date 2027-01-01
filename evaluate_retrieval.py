"""Small offline smoke benchmark; measures retrieval, not legal correctness."""
from pathlib import Path
from rag_core import BM25Index, load_public
from question_router import local_plan, retrieve_planned

# Labels identify the pages expected for these specific questions in the bundled snapshot.
CASES = [
    ("What are fundamental rights?", {("VKL-001", 5), ("VKL-001", 6)}),
    ("What are my consumer rights in India?", {("VKL-009", 3), ("VKL-009", 4)}),
    ("What is Article 21A?", {("VKL-001", 42)}),
    ("What legal protections are available against domestic violence?", {("VKL-020", 8), ("VKL-020", 9), ("VKL-020", 10)}),
    ("What is BNS?", {("VKL-002", 1)}),
    ("What is the RTI Act?", {("VKL-038", 1)}),
    ("What is Code on Wages?", {("VKL-030", 1)}),
]

def evaluate():
    corpus = Path(__file__).resolve().parent / "data" / "Vakeel_AI_Lightweight_RAG_Dataset.zip"
    index = BM25Index(load_public(corpus))
    hit = recall = rr = 0.0
    for question, expected in CASES:
        actual = [(p.source_id, p.page) for p in retrieve_planned(index, question, "", local_plan(question), k=3)]
        ranks = [i for i, row in enumerate(actual, 1) if row in expected]
        found = set(actual) & expected
        hit += bool(found)
        recall += len(found) / len(expected)
        rr += 1 / min(ranks) if ranks else 0
        print(f"{'HIT ' if found else 'MISS'} | {len(found)}/{len(expected)} expected pages | {question}")
    n = len(CASES)
    result = {"hit_rate_at_3":hit/n, "mean_page_recall_at_3":recall/n, "mrr_at_3":rr/n}
    print("\nOffline retrieval smoke benchmark (7 curated questions)")
    for label, value in result.items():
        print(f"{label}: {value:.3f}")
    print("Not an independent accuracy test. Does not evaluate answer faithfulness, legal validity or live APIs.")
    return result

if __name__ == "__main__":
    evaluate()
