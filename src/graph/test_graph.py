from src.graph.workflow import rag_graph

result = rag_graph.invoke({
    "question": "What due diligence must an RE perform before engaging an LSP?"
})

print("\nANSWER:")
print(result["answer"].model_dump_json(indent=4))

print("\nVALIDATION:")
print(result["validation"])