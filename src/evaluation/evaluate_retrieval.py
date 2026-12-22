import json

from src.retrieval.hybrid import hybrid_search
from src.evaluation.retrieval_metrics import (
    hit_rate_at_k,
    recall_at_k
)


with open("data/evaluation/retrieval_test.json", encoding="utf-8") as f:
    dataset = json.load(f)


hit_rates = []
recalls = []


for item in dataset:
    
    results = hybrid_search(item["question"])

    retrieved_ids = [chunk_id for chunk_id, score in results]

    relevant_ids = item["relevant_clauses"]

    hit_rates.append(hit_rate_at_k(retrieved_ids, relevant_ids))
    recalls.append(recall_at_k(retrieved_ids, relevant_ids))


print("Hit Rate@5:", sum(hit_rates) / len(hit_rates))
print("Recall@5:", sum(recalls) / len(recalls))