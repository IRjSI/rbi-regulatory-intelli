import os
import json

from groq import Groq
from src.generation.schemas import RegulatoryAnswer

from dotenv import load_dotenv

load_dotenv()


client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"


def generate_answer(query, context):

    context_text = "\n\n".join(
        f"""
            Document: {item['document_id']}
            Clause: {item['clause_no']}
            Heading: {item['heading']}
            Page: {item['page_start']}
            Text: {item['text']}
        """
        for item in context
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "system",
            "content": f"""
                You are an RBI regulatory research assistant.

                Answer the user's question using ONLY the
                provided regulatory context.

                Rules:
                1. Do not invent regulatory requirements.
                2. If the context is insufficient, say so.
                3. Cite the document ID and clause number
                   supporting each important claim.
                4. Distinguish explicit requirements from
                   your interpretation.
                5. Return valid JSON matching this schema: {RegulatoryAnswer.model_json_schema()}
            """
        }, {
            "role": "user",
            "content": f"""
                Question:
                {query}

                Regulatory context:
                {context_text}
            """
        }],
        response_format={"type": "json_object"},
        temperature=0.2
    )

    output = response.choices[0].message.content

    return RegulatoryAnswer.model_validate_json(output)