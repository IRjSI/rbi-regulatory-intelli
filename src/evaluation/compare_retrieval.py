import json
from pathlib import Path

from src.retrieval.child_bm25 import retrieve_bm25_children
from src.retrieval.child_search import retrieve_dense_children
from src.retrieval.child_hybrid import reciprocal_rank_fusion
from src.retrieval.reranker import rerank


BASE_DIR = Path(__file__).resolve().parents[2]

BENCHMARK_PATH = BASE_DIR / "data/evaluation/retrieval_test.json"
CHILDREN_PATH = BASE_DIR / "data/processed/child_chunks.json"
OUTPUT_PATH = BASE_DIR / "data/evaluation/retrieval_comparison.json"

K = 5
CANDIDATE_K = 40

with open(BENCHMARK_PATH, "r", encoding="utf-8") as f:
    benchmark = json.load(f)

with open(CHILDREN_PATH, "r", encoding="utf-8") as f:
    children = json.load(f)

child_lookup = {
    child["child_id"]: child
    for child in children
}


def get_parent_ids(ranked_children, top_k=K):
    parent_ids = []
    seen = set()

    for child in ranked_children:
        parent_id = child["parent_id"]

        if parent_id not in seen:
            parent_ids.append(parent_id)
            seen.add(parent_id)

        if len(parent_ids) == top_k:
            break

    return parent_ids


def dense_retrieval(query):
    results = retrieve_dense_children(
        query,
        top_k=CANDIDATE_K
    )

    return get_parent_ids(results)


def hybrid_retrieval(query, use_reranker=False):
    bm25_results = retrieve_bm25_children(
        query,
        top_k=CANDIDATE_K
    )

    dense_results = retrieve_dense_children(
        query,
        top_k=CANDIDATE_K
    )

    fused = reciprocal_rank_fusion([
        bm25_results,
        [result["child_id"] for result in dense_results]
    ])

    candidates = [
        child_lookup[child_id]
        for child_id, _ in fused[:CANDIDATE_K]
        if child_id in child_lookup
    ]

    if use_reranker and candidates:
        candidates = rerank(
            query,
            candidates,
            top_k=len(candidates)
        )

    return get_parent_ids(candidates)


def calculate_metrics(retrieved, relevant):
    relevant = set(relevant)
    retrieved = retrieved[:K]

    hits = len(set(retrieved) & relevant)

    reciprocal_rank = 0

    for rank, parent_id in enumerate(retrieved, start=1):
        if parent_id in relevant:
            reciprocal_rank = 1 / rank
            break

    return {
        "hit_rate": int(hits > 0),
        "recall": hits / len(relevant) if relevant else 0,
        "precision": hits / K,
        "mrr": reciprocal_rank
    }


def evaluate():
    methods = {
        "dense": dense_retrieval,
        "hybrid": lambda q: hybrid_retrieval(q, False),
        "hybrid_reranked": lambda q: hybrid_retrieval(q, True)
    }

    results = {}

    for method_name, retrieval_fn in methods.items():
        per_query = []

        for item in benchmark:
            question = item["question"]
            relevant = item["relevant_clauses"]

            retrieved = retrieval_fn(question)

            metrics = calculate_metrics(retrieved, relevant)

            per_query.append({
                "question": question,
                "relevant_clauses": relevant,
                "retrieved_clauses": retrieved,
                **metrics
            })

        count = len(per_query)

        results[method_name] = {
            "hit_rate_at_5": sum(
                x["hit_rate"] for x in per_query
            ) / count,

            "recall_at_5": sum(
                x["recall"] for x in per_query
            ) / count,

            "precision_at_5": sum(
                x["precision"] for x in per_query
            ) / count,

            "mrr_at_5": sum(
                x["mrr"] for x in per_query
            ) / count,

            "per_query": per_query
        }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"Evaluated {len(benchmark)} queries\n")

    for method, metrics in results.items():
        print(f"\n{method.upper()}")

        for metric, value in metrics.items():
            if metric != "per_query":
                print(f"{metric}: {value:.4f}")

    print(f"\nDetailed results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    evaluate()
