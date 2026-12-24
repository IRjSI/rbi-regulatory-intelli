import os
import json

from groq import Groq
from src.generation.schemas import RegulatoryAnswer

from dotenv import load_dotenv

load_dotenv()


client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"


def generate_answer(query, context, as_of_date):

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

                Answer using ONLY the supplied regulatory context.

                GENERAL RULES:
                1. Do not invent regulatory requirements or dates.
                2. Distinguish explicit regulatory requirements from interpretation.
                3. If evidence is insufficient, clearly state the limitation.
                4. Cite the document ID and clause number for important claims.

                REGULATORY APPLICABILITY:

                Determine whether each relevant provision was applicable
                on the supplied as-of date.

                Follow these rules:
                1. Find the relevant commencement provisions.
                2. Apply the general commencement date to provisions unless
                a specific provision has a different effective date.
                3. Account for provision-specific effective dates.
                4. Consider amendments, repeals and supersession only when
                supported by the supplied context.
                5. Never assume publication date equals effective date.
                6. Do not classify a provision as unknown merely because
                its individual clause does not repeat its effective date.
                7. If the available evidence cannot establish applicability,
                classify it as unknown.

                Allowed applicability classifications:
                - applicable
                - not_yet_effective
                - repealed_or_superseded
                - unknown

                CITATIONS:
                1. supporting_text must be copied verbatim from context.
                2. Do not use ellipses or shorten quotations.
                3. Each quotation must be one continuous excerpt.
                4. Cite commencement provisions when explaining applicability.
                5. Never fabricate a citation.

                Return valid JSON matching this schema:
                {RegulatoryAnswer.model_json_schema()}
            """
        }, {
            "role": "user",
            "content": f"""
                Question:
                {query}

                As-of date:
                {as_of_date}

                Regulatory context:
                {context_text}
            """
        }],
        response_format={"type": "json_object"},
        temperature=0.2
    )

    output = response.choices[0].message.content

    return RegulatoryAnswer.model_validate_json(output)