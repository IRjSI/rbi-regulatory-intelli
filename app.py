import streamlit as st
from datetime import date

from src.graph.workflow import rag_graph

st.set_page_config(
    page_title="RBI Regulatory Intelligence.",
    page_icon="🪙",
    layout="wide"
)

st.title("RBI Regulatory Intelligence.")

with st.form("query_form"):
    col1, col2 = st.columns([3, 1])

    with col1:
        question = st.text_input(
            "Regulatory Question",
            placeholder="e.g., What are the KYC norms for Digital Lending?",
        )

    with col2:
        as_of_date = st.date_input("As-of Date", value=date.today())

    submitted = st.form_submit_button("Analyze Regulations", type="primary")


if submitted:
    if not question.strip():
        st.error("Please enter a regulatory question.")
    else:
        with st.spinner("Retrieving and analyzing RBI Digital Lending Directions..."):
            result = rag_graph.invoke({
                "question": question,
                "as_of_date": str(as_of_date),
                "retry_count": 0,
            })

        answer = result["answer"]

        if answer.insufficient_context:
            st.warning(
                "The available regulatory context is insufficient "
                "to answer the question completely."
            )

        st.subheader("Answer")
        st.write(answer.answer)

        if answer.requirements:
            st.subheader("Regulatory Requirements")

            for requirement in answer.requirements:
                st.markdown(f"**{requirement.requirement}**")

                for citation in requirement.citations:
                    st.caption(
                        f"Clause {citation.clause_no} | "
                        f"{citation.document_id}"
                    )
                    st.markdown(f"> {citation.supporting_text}")

        if answer.interpretation.text:
            st.subheader("Interpretation")
            st.write(answer.interpretation.text)

        validation = result["validation"]

        st.subheader("Citation Validation")

        if not answer.requirements and not answer.interpretation.citations:
            st.info("No citations were generated to validate.")
        elif validation["is_valid"]:
            st.success("All citations passed validation.")
        else:
            st.error("Citation validation failed.")
            for error in validation["errors"]:
                st.write(f"- {error}")

        
        for requirement in answer.requirements:
            st.markdown(f"**{requirement.requirement}**")
            for citation in requirement.citations:
                st.caption(
                    f"Clause {citation.clause_no} | {citation.document_id}"
                )
                st.markdown(f"> {citation.supporting_text}")

        st.subheader("Interpretation")
        st.write(answer.interpretation.text)

        st.subheader("Citation Validation")
        validation = result["validation"]

        if validation["is_valid"]:
            st.success("All citations passed validation.")
        else:
            st.error("Citation validation failed.")
            for error in validation["errors"]:
                st.write(f"- {error}")