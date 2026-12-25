import os
import json

from groq import Groq

from src.evaluation.schemas import EvaluationResult

from typing import List
from dotenv import load_dotenv

load_dotenv()


llm_judge = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"


def answer_coverage(question, answer, expected_points, context):

    evaluation_input = {
        "question": question,
        "expected_points": expected_points,
        "generated_answer": answer.model_dump(),
        "retrieved_context": [
            {
                "clause_no": item["clause_no"],
                "text": item["text"][:2500]
            }
            for item in context
        ]
    }

    response = llm_judge.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": f"""
                You are an evaluator of regulatory RAG systems.

                Evaluate whether each expected point is semantically
                covered by the generated answer.

                Rules:
                1. Accept paraphrases and equivalent wording.
                2. Do not require exact phrase matching.
                3. A point is covered only if the answer communicates
                   its essential meaning.
                4. Check whether the retrieved context supports it.
                5. Do not give credit for unsupported claims.
                6. Return valid JSON only.
                7. Return valid JSON matching this schema: {EvaluationResult.model_json_schema()}
                """
            },
            {
                "role": "user",
                "content": json.dumps(evaluation_input)
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    result = EvaluationResult.model_validate_json(
        response.choices[0].message.content
    )

    covered = sum(
        item.covered and item.supported_by_context
        for item in result.results
    )

    total = len(expected_points)

    return {
        "coverage": covered / total if total else 0.0,
        "details": [
            item.model_dump()
            for item in result.results
        ]
    }