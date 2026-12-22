from pydantic import BaseModel
from typing import List


class Citation(BaseModel):
    document_id: str
    clause_no: str
    subparagraph: str
    supporting_text: str


class RegulatoryRequirement(BaseModel):
    requirements: str
    citations: List[Citation]


class RegulatoryAnswer(BaseModel):
    answer: str
    requirements: List[RegulatoryRequirement]
    interpretation: str
    insufficient_context: bool