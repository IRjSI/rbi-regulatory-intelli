# Hit Rate@K: Did retrieval find at least one relevant clause in its top K results?
def hit_rate_at_k(retrieved, relevant, k=5):
    
    retrieved_top_k = set(retrieved[:k])

    return int(bool(retrieved_top_k & set(relevant)))


# Recall@K: What proportion of all relevant clauses did retrieval find?
def recall_at_k(retrieved, relevant, k=5):

    retrieved_top_k = set(retrieved[:k])
    relevant = set(relevant)

    if not relevant:
        return 0.0

    return len(retrieved_top_k & relevant) / len(relevant)