from collections import defaultdict
from src.retrieval.bm25 import retrieve_bm25
from src.retrieval.search import retrieve_dense
from src.retrieval.reranker import rerank
from src.retrieval.context import get_clause_context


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


def hybrid_search(query, top_k=5, filters=None):

    # get 20 from each
    bm25_results = retrieve_bm25(query, top_k=20, filters=filters)
    dense_results = retrieve_dense(query, top_k=20, filters=filters)

    fused = reciprocal_rank_fusion(
        [bm25_results, dense_results]
    )[:40]

    # get the chunks corresponding to chunk_ids
    candidates = get_clause_context(fused)

    # rerank (cross-encoder)
    reranked_result = rerank(query, candidates, top_k=top_k)

    return reranked_result