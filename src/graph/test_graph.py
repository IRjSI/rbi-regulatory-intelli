from src.graph.workflow import rag_graph

result = rag_graph.invoke({
    "question": "What are the RBI's capital adequacy requirements for banks?",
    "as_of_date": "2025-07-01",
    "retry_count": 0
})

print("\nANSWER:")
print(result["answer"].model_dump_json(indent=2))

print("\nVALIDATION:")
print(result["validation"])

print("\nRETRIEVED PARENT CLAUSES:")
for clause in result["context"]:
    print(
        clause["clause_no"],
        clause["heading"]
    )