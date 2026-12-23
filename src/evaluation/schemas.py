from pydantic import BaseModel

class EvaluationItem(BaseModel):
    point: str
    covered: bool
    supported_by_context: bool
    reason: str

class EvaluationResult(BaseModel):
    results: list[EvaluationItem]