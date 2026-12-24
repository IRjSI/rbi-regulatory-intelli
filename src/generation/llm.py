import os

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from src.generation.schemas import RegulatoryAnswer

from dotenv import load_dotenv

load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    max_tokens=2048
)

structured_llm = llm.with_structured_output(
    RegulatoryAnswer,
    method="json_schema",
    strict=True
)


EXISTING_SYSTEM_PROMPT = """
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
    1. Every regulatory requirement must have at least one citation.
    2. Every factual claim about regulatory applicability must have
       at least one citation inside interpretation.citations.
    3. Cite commencement provisions when explaining effective dates
       or applicability. For example, cite Clause 2 when relying on
       its general commencement rule or provision-specific exceptions.
    4. supporting_text must be copied verbatim from the supplied context.
    5. Do not use ellipses or shorten quotations.
    6. Each quotation must be one continuous excerpt.
    7. The document_id and clause_no must match the cited context.
    8. Never fabricate a citation.
    9. If sufficient supporting evidence is unavailable, state the
       limitation and set insufficient_context to true.
"""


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

    messages = ChatPromptTemplate.from_messages([
        ("system", EXISTING_SYSTEM_PROMPT),
        ("human", """
            Question:
            {query}

            As-of date:
            {as_of_date}

            Regulatory context:
            {context_text}
        """)
    ])

    chain = messages | structured_llm

    return chain.invoke({
        "query": query,
        "as_of_date": as_of_date,
        "context_text": context_text
    })
