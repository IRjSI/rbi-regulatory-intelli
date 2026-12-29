import json
from rank_bm25 import BM25Okapi


with open("data/processed/child_chunks.json", "r", encoding="utf-8") as f:
    children = json.load(f)


tokenized_docs = [
    child["text"].lower().split()
    for child in children
]


bm25 = BM25Okapi(tokenized_docs)


def retrieve_bm25_children(query, top_k=10, filters=None):
    eligible_indices = list(range(len(children)))

    if filters:
        for field, condition in filters.items():
            if "$eq" in condition:
                eligible_indices = [
                    i for i in eligible_indices
                    if str(children[i].get(field)) == str(condition["$eq"])
                ]

    if not eligible_indices:
        return []

    scores = bm25.get_scores(query.lower().split())

    ranked_indices = sorted(
        eligible_indices,
        key=lambda i: scores[i],
        reverse=True
    )

    return [
        children[i]["child_id"]
        for i in ranked_indices[:top_k]
    ]