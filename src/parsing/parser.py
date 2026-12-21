import re
import json

patterns = {
    "chapter": re.compile(r"^Chapter\s+[IVXLCDM]+:"),
    "section": re.compile(r"^\d+\.\s+[A-Z]"),
    "subclause": re.compile(r"^\(\d+\)"),
    "item": re.compile(r"^\([a-z]\)"),
}


clauses = []
current_clause = None

with open("data/processed/pages.json", "r", encoding="utf-8") as f:
    doc = json.load(f)


for page in doc:
    for line in page["text"].splitlines():
        clean_line = line.strip()
        if not clean_line:
            continue

        # 1. Detect heading / clause
        matched_type = None
        for label, pattern in patterns.items():
            if pattern.match(clean_line):
                matched_type = label
                break

        # 2. If a new clause starts:
        if matched_type:
            # Save the previous clause (if one exists)
            if current_clause is not None:
                clauses.append(current_clause)

            # Initialize a new clause
            current_clause = {
                "document_id": "RBI_DL_2025",
                "type": matched_type,
                "heading": clean_line,
                "page_start": page["page_number"],
                "text": clean_line,
            }

        # 3. Otherwise:
        elif current_clause is not None:
            # Append line to current_clause["text"]
            current_clause["text"] += " " + clean_line

# Don't forget to save the very last clause after the loop finishes!
if current_clause is not None:
    clauses.append(current_clause)

# Optional: Save the result to a new JSON file
with open("data/processed/clauses.json", "w", encoding="utf-8") as out_f:
    json.dump(clauses, out_f, indent=2, ensure_ascii=False)

print(f"Extracted {len(clauses)} clauses.")