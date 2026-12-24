from typing import TypedDict

class RAGState(TypedDict, total=False):
    question: str
    retrieved_children: list[dict[str, any]]
    context: list[dict[str, any]]
    answer: any
    validation: dict[str, any]
    retry_count: int
    as_of_date: str