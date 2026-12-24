import re


def split_into_children(clause):
    text = clause["text"]

    # Match Roman-numeral subclauses at the beginning
    # of a line or after a sentence boundary.
    pattern = re.compile(
        r"(?<!\w)(?<!\.)\b"
        r"(i{1,3}|iv|v|vi{0,3}|ix|x)"
        r"\.\s+",
        re.IGNORECASE
    )

    matches = list(pattern.finditer(text))

    children = []

    for i, match in enumerate(matches):
        start = match.start()
        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        subclause_text = text[start:end].strip()

        # Ignore empty or obviously invalid segments.
        if not subclause_text:
            continue

        subclause = match.group(1).lower()

        children.append({
            "child_id": f"{clause['chunk_id']}_{subclause}",
            "parent_id": clause["chunk_id"],
            "document_id": clause["document_id"],
            "chapter": clause["chapter"],
            "clause_no": clause["clause_no"],
            "heading": clause["heading"],
            "subclause": subclause,
            "page_start": clause["page_start"],
            "status": clause["status"],
            "doc_type": clause["doc_type"],
            "text": subclause_text
        })

    if not children:
        children.append({
            "child_id": f"{clause['chunk_id']}_whole",
            "parent_id": clause["chunk_id"],
            "document_id": clause["document_id"],
            "chapter": clause["chapter"],
            "clause_no": clause["clause_no"],
            "heading": clause["heading"],
            "subclause": None,
            "page_start": clause["page_start"],
            "status": clause["status"],
            "doc_type": clause["doc_type"],
            "text": clause["text"]
        })

    return children
