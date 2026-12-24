
from src.retrieval.child_search import retrieve_dense_children

query = "What due diligence must an RE perform before engaging an LSP?"

results = retrieve_dense_children(query, top_k=5)

for result in results:
    print("\nChild ID:", result["child_id"])
    print("Parent ID:", result["parent_id"])
    print("Clause:", result["clause_no"])
    print("Subclause:", result["subclause"])
    print("Text:", result["text"])
