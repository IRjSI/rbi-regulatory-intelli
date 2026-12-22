from src.retrieval.hybrid import hybrid_search
from src.retrieval.context import get_clause_context
from src.generation.llm import generate_answer

query = "What due diligence must an RE perform before engaging an LSP?"

results = hybrid_search(query)
context = get_clause_context(results)

answer = generate_answer(query, context)

print(answer.model_dump_json(indent=2))