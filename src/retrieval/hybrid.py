from collections import defaultdict
from src.retrieval.bm25 import retrieve_bm25
from src.retrieval.search import retrieve_dense


def reciprocal_rank_fusion(rankings, k=60):
    fused_scores = defaultdict(float)

    for ranking in rankings:
        for rank, chunk_id in enumerate(ranking, start=1):
            fused_scores[chunk_id] += 1 / (k + rank)

    return sorted(
        fused_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )


def hybrid_search(query, top_k=5):
    bm25_results = retrieve_bm25(query, top_k)
    dense_results = retrieve_dense(query, top_k)

    fused = reciprocal_rank_fusion(
        [bm25_results, dense_results]
    )

    return fused[:top_k]