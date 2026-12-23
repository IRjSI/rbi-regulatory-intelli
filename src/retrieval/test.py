# calculate hit_rate and recall at k

import json

from src.retrieval.hybrid import hybrid_search, reciprocal_rank_fusion
from src.retrieval.bm25 import retrieve_bm25
from src.retrieval.search import retrieve_dense
from src.retrieval.context import get_clause_context

with open("data/evaluation/answer_test.json", encoding="utf-8") as f:
    dataset = json.load(f)

with open("data/processed/clauses.json", encoding="utf-8") as f:
    clauses = json.load(f)

clause_lookup = {
    str(clause["clause_no"]): clause["chunk_id"]
    for clause in clauses
}

baseline_hits = 0
reranked_hits = 0

baseline_recall = 0
reranked_recall = 0

total_relevant = 0

for item in dataset:
    query = item["question"]

    relevant_ids = {
        clause_lookup[number]
        for number in item["relevant_clause_numbers"]
        if number in clause_lookup
    }

    # 1. Baseline retrieval
    bm25_results = retrieve_bm25(query, 20)
    dense_results = retrieve_dense(query, 20)

    fused = reciprocal_rank_fusion(
        [bm25_results, dense_results]
    )

    baseline_results = get_clause_context(fused[:5])

    # 2. Retrieval with reranking
    reranked_results = hybrid_search(query, top_k=5)

    baseline_ids = {
        clause["chunk_id"] for clause in baseline_results
    }

    reranked_ids = {
        clause["chunk_id"] for clause in reranked_results
    }

    # 3. Calculate metrics
    baseline_relevant = len(baseline_ids & relevant_ids)
    reranked_relevant = len(reranked_ids & relevant_ids)

    baseline_hits += int(baseline_relevant > 0)
    reranked_hits += int(reranked_relevant > 0)

    baseline_recall += baseline_relevant
    reranked_recall += reranked_relevant

    total_relevant += len(relevant_ids)

    print(f"\nQUESTION: {query}")
    print(f"Relevant clauses: {item['relevant_clause_numbers']}")

    print(f"Baseline: {baseline_relevant}/{len(relevant_ids)} relevant")
    print(f"Reranked: {reranked_relevant}/{len(relevant_ids)} relevant")

# 4. Final metrics
total_questions = len(dataset)

print("\n========== EVALUATION SUMMARY ==========")

print(
    f"Baseline Hit Rate@5: "
    f"{baseline_hits / total_questions:.3f}"
)

print(
    f"Reranked Hit Rate@5: "
    f"{reranked_hits / total_questions:.3f}"
)

print(
    f"Baseline Recall@5: "
    f"{baseline_recall / total_relevant:.3f}"
)

print(
    f"Reranked Recall@5: "
    f"{reranked_recall / total_relevant:.3f}"
)
