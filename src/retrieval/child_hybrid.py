import json
from collections import defaultdict

from src.retrieval.child_bm25 import retrieve_bm25_children
from src.retrieval.child_search import retrieve_dense_children
from src.retrieval.reranker import rerank
from src.retrieval.parent_context import expand_to_parents


with open("data/processed/child_chunks.json", "r", encoding="utf-8") as f:
    children = json.load(f)

def reciprocal_rank_fusion(rankings, k=60):
    fused_scores = defaultdict(float)

    for ranking in rankings:
        for rank, child_id in enumerate(ranking, start=1):
            fused_scores[child_id] += 1 / (k + rank)

    return sorted(
        fused_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )


def child_hybrid_search(query, top_k=5, filters=None):
    bm25_results = retrieve_bm25_children(
        query, top_k=20, filters=filters
    )

    dense_results = retrieve_dense_children(
        query, top_k=20, filters=filters
    )

    fused = reciprocal_rank_fusion([
        bm25_results,
        [result["child_id"] for result in dense_results]
    ])

    # Map child IDs to their complete records.
    child_lookup = {
        child["child_id"]: child
        for child in children
    }

    candidates = [
        child_lookup[child_id]
        for child_id, _ in fused[:40]
        if child_id in child_lookup
    ]

    print(
        query,
        [candidate["child_id"] for candidate in candidates]
    )

    reranked = rerank(query, candidates, top_k=top_k)

    parents = expand_to_parents(reranked)

    return {
        "retrieved_children": reranked,
        "context": parents
    }
