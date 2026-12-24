from pydantic import BaseModel
from typing import List


class Citation(BaseModel):
    document_id: str
    clause_no: str
    subparagraph: str
    supporting_text: str


class RegulatoryRequirement(BaseModel):
    requirement: str
    citations: List[Citation]

class Interpretation(BaseModel):
    text: str
    citations: List[Citation]

class RegulatoryAnswer(BaseModel):
    answer: str
    requirements: List[RegulatoryRequirement]
    interpretation: Interpretation
    insufficient_context: bool