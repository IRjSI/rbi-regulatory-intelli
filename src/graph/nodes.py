from src.retrieval.child_hybrid import child_hybrid_search
from src.generation.llm import generate_answer
from src.generation.validation import validate_citations


def retrieve_node(state):
    results = child_hybrid_search(query=state["question"])

    return {
        "retrieved_children": results["retrieved_children"],
        "context": results["context"],
    }


def generate_node(state):
    answer = generate_answer(query=state["question"], context=state["context"])

    return {
        "answer": answer["answer"]
    }


def validate_node(state):
    validation = validate_citations(answer=state["answer"], context=state["context"])

    return {
        "validation": validation
    }