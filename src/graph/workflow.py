from langgraph.graph import StateGraph, START, END

from src.graph.state import RAGState
from src.graph.nodes import (
    retrieve_node,
    generate_node,
    validate_node
)


def build_graph():
    graph = StateGraph(RAGState)

    graph.add_node("retrieve", retrieve_node)
    graph.add_node("generate", generate_node)
    graph.add_node("validate", validate_node)

    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", "validate")
    graph.add_edge("validate", END)

    return graph.compile()


rag_graph = build_graph()