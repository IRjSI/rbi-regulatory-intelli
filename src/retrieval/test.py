from src.retrieval.hybrid import hybrid_search
from src.retrieval.context import get_clause_context

query = "What due diligence must an RE perform before engaging an LSP?"

results = hybrid_search(query)
context = get_clause_context(results)

for clause in context:
    print(f"\nClause: {clause['clause_no']}")
    print(f"Heading: {clause['heading']}")
    print(f"Page: {clause['page_start']}")
    print(f"Text: {clause['text'][:500]}")