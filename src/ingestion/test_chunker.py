import json
from src.ingestion.child_chunker import split_into_children

with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    clauses = json.load(f)


all_children = []

for clause in clauses:
    all_children.append(split_into_children(clause))


flat_children = [
    child
    for parent_children in all_children
    for child in parent_children
]

with open(
    "data/processed/child_chunks.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(flat_children, f, indent=4, ensure_ascii=False)

print(f"Parent clauses: {len(clauses)}")
print(f"Child chunks: {len(flat_children)}")