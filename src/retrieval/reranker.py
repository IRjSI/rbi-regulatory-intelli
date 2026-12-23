from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank(query, candidates, top_k=5):

    pairs = [
        (query, clause["text"])
        for clause in candidates
    ]

    scores = reranker.predict(pairs)


    ranked = sorted(
        zip(candidates, scores),
        key=lambda x: x[1],
        reverse=True
    )

    return [
        {
            **clause,
            "rerank_score": float(score)
        }
        for clause, score in ranked[:top_k]
    ]