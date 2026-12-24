from src.retrieval.child_hybrid import child_hybrid_search
from src.generation.llm import generate_answer
from src.generation.validation import validate_citations
from src.retrieval.parent_context import parent_lookup


def retrieve_node(state):
    results = child_hybrid_search(query=state["question"])

    context = results["context"]

    commencement = parent_lookup.get("RBI_DL_2025_0023")

    if commencement and not any(
        item["clause_no"] == commencement["chunk_id"]
        for item in context
    ):
        context.append(commencement)

    return {
        "retrieved_children": results["retrieved_children"],
        "context": context,
    }


def generate_node(state):
    answer = generate_answer(
        query=state["question"],
        context=state["context"],
        as_of_date=state["as_of_date"]
    )

    return {
        "answer": answer
    }


def validate_node(state):
    validation = validate_citations(
        answer=state["answer"],
        context=state["context"]
    )

    return {
        "validation": validation,
        "retry_count": state.get("retry_count", 0) + 1
    }


def should_retry(state):
    if state["validation"]["is_valid"]:
        return "end"

    if state["retry_count"] >= 2:
        return "end" 

    return "generate"
