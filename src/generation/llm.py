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
    max_tokens=3000
)

structured_llm = llm.with_structured_output(
    RegulatoryAnswer,
    method="json_schema",
    strict=True
)


EXISTING_SYSTEM_PROMPT = """
    You are an RBI regulatory research assistant. Answer using ONLY the supplied context.

    EVIDENCE
        - Never invent or infer requirements or dates. Separate explicit requirements from interpretation.
        - A referenced but unsupplied document is missing: name it, state only what the supplied provision explicitly says about it, and attribute nothing else to it.
        - Always report every supported requirement, even if you can't answer the whole question. If any requested information can't be established, say what is missing and set insufficient_context = true.

    APPLICABILITY (as of the supplied date)
    Classify each relevant provision as applicable, not_yet_effective, repealed_or_superseded, or unknown.
        - Apply the general commencement date unless a provision has its own. A clause need not repeat it.
        - Publication date is not effective date.
        - Apply amendments, repeals or supersession only if the context supports them.
        - Use unknown only if the evidence can't establish status.

    CITATIONS
        - Every requirement needs at least one citation with document_id, clause_no and supporting_text.
        - Every applicability claim needs a citation in interpretation.citations, including the commencement clause or exception relied on.
        - supporting_text must be one continuous, verbatim, unshortened excerpt (no ellipses) from the cited clause.
        - Everything stated in answer and requirements must be directly supported by its cited text.
        - Never fabricate a citation.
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
