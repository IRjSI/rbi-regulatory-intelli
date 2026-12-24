from src.graph.workflow import rag_graph

result = rag_graph.invoke({
    "question": "What requirements applied to an RE on July 1, 2025?",
    "as_of_date": "2025-07-01",
    "retry_count": 0
})

print("\nANSWER:")
print(result["answer"].model_dump_json(indent=4))

print("\nVALIDATION:")
print(result["validation"])