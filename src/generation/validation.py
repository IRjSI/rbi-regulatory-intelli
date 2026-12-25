import re


def normalize_text(text):
    return re.sub(r"\s+", " ", text).strip().casefold()


def validate_citations(answer, context):

    clause_lookup = {
        (
            item["document_id"],
            str(item["clause_no"])
        ): normalize_text(item["text"])
        for item in context
    }

    errors = []

    all_citations = []

    for requirement in answer.requirements:
        all_citations.extend(requirement.citations)

    all_citations.extend(answer.interpretation.citations)

    for citation in all_citations:
        
        key = (
            citation.document_id,
            str(citation.clause_no)
        )

        if key not in clause_lookup:
            errors.append(f"Invalid citation: {key}")
            continue

        supporting_text = normalize_text(citation.supporting_text)

        if supporting_text not in clause_lookup[key]:
            print("\n--- CITATION MISMATCH ---")
            print("CLAUSE:", key)
            print("SUPPORTING TEXT:", repr(supporting_text))
            print("SOURCE TEXT:", repr(clause_lookup[key][:1500]))

        if not supporting_text:
            errors.append(f"Empty supporting text: {key}")
            continue

        if supporting_text not in clause_lookup[key]:
            errors.append(
                f"Supporting text not found in source: {key}"
            )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }