import json


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


registry = load_json("data/processed/document_registry.json")

provisions = load_json("data/processed/provision_metadata.json")

documents = {
    doc["document_id"]: doc
    for doc in registry
}

provision_lookup = {
    (item["document_id"], item["clause_no"]): item
    for item in provisions
}


def enrich(records):
    for record in records:
        doc = documents.get(record["document_id"], {})

        provision = provision_lookup.get(
            (record["document_id"], record["clause_no"]),
            {}
        )

        record["published_date"] = doc.get("published_date")
        record["document_status"] = doc.get("status")
        record["doc_type"] = doc.get("doc_type")
        record["supersedes"] = doc.get("supersedes", [])
        record["effective_date"] = provision.get("effective_date")

    return records


clauses = enrich(load_json("data/processed/clauses.json"))
children = enrich(load_json("data/processed/child_chunks.json"))

for path, records in [
    ("data/processed/clauses.json", clauses),
    ("data/processed/child_chunks.json", children)
]:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=4, ensure_ascii=False)

print("Updated parent clauses:", len(clauses))
print("Updated child chunks:", len(children))
