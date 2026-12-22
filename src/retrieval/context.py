import json


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    clauses = json.load(f)


clause_lookup = {
    clause["chunk_id"]: clause
    for clause in clauses
}


def get_clause_context(hybrid_results):
    
    context = []

    for chunk_id, score in hybrid_results:
        clause = clause_lookup.get(chunk_id)

        if clause:
            context.append({
                "chunk_id": chunk_id,
                "score": score,
                "document_id": clause["document_id"],
                "chapter": clause["chapter"],
                "clause_no": clause["clause_no"],
                "heading": clause["heading"],
                "page_start": clause["page_start"],
                "text": clause["text"]
            })

    return context