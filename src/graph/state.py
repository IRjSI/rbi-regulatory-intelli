from typing import TypedDict, Any

class RAGState(TypedDict, total=False):
    question: str
    retrieved_children: list[dict[str, Any]]
    context: list[dict[str, Any]]
    answer: Any
    validation: dict[str, Any]
    retry_count: int
    as_of_date: str