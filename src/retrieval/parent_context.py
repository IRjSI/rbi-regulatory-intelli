import json


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    parents = json.load(f)


parent_lookup = {
    parent["chunk_id"]: parent
    for parent in parents
}


def expand_to_parents(child_results):
    
    expanded = []
    seen = set()

    for child in child_results:
        parent_id = child["parent_id"]

        if parent_id in seen:
            continue

        parent = parent_lookup.get(parent_id)

        if parent:
            expanded.append(parent)

            seen.add(parent_id)


    return expanded