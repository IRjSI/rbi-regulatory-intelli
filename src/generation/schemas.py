from pydantic import BaseModel, Field
from typing import List


class Citation(BaseModel):
    document_id: str = Field(min_length=1)
    clause_no: str = Field(min_length=1)
    subparagraph: str = Field(min_length=1)
    supporting_text: str = Field(min_length=1)


class RegulatoryRequirement(BaseModel):
    requirement: str = Field(min_length=1)
    citations: List[Citation] = Field(min_length=1)

class Interpretation(BaseModel):
    text: str
    citations: List[Citation]

class RegulatoryAnswer(BaseModel):
    answer: str = Field(min_length=1)
    requirements: List[RegulatoryRequirement]
    interpretation: Interpretation
    insufficient_context: bool