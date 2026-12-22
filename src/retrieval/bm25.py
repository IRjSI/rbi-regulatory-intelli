import json
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv

load_dotenv()


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    doc = json.load(f)


tokenized_doc = [clause["text"].lower().split() for clause in doc]

bm25 = BM25Okapi(tokenized_doc)


def retrieve_bm25(query, top_k=5):

    tokenized_query = query.lower().split()

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = scores.argsort()[::-1][:top_k]

    bm25_ranking = [
        doc[i]["chunk_id"]
        for i in ranked_indices
    ]

    return bm25_ranking