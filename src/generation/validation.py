def validate_citations(answer, context):

    clause_lookup = {
        (
            item["document_id"],
            str(item["clause_no"])
        ): item["text"]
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

        source_text = clause_lookup[key]

        supporting_text = citation.supporting_text.strip()

        if not supporting_text:
            errors.append(f"Empty supporting text: {key}")
            continue

        if supporting_text.lower() not in source_text.lower():
            errors.append(
                f"Supporting text not found in source: {key}"
            )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }