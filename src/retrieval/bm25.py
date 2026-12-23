import json
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv

load_dotenv()


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    clauses = json.load(f)


tokenized_doc = [clause["text"].lower().split() for clause in clauses]

bm25 = BM25Okapi(tokenized_doc)


def retrieve_bm25(query, top_k=5, filters=None):

    filtered_clauses = clauses

    if filters:
        for field, condition in filters.items():
            if "$eq" in condition:
                filtered_clauses = [
                    clause for clause in filtered_clauses
                    if str(clause.get(field)) == str(condition["$eq"])
                ]

    if not filtered_clauses:
        return []
    

    tokenized_query = query.lower().split()

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = scores.argsort()[::-1][:top_k]

    bm25_ranking = [
        filtered_clauses[i]["chunk_id"]
        for i in ranked_indices
    ]

    return bm25_ranking