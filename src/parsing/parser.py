import re
import json

chapter_pattern = re.compile(
    r"^Chapter\s+[IVXLCDM]+:"
)

section_pattern = re.compile(
    r"^(\d+)\.\s+(.+)"
)

clauses = []
current_chapter = None
current_clause = None

with open("data/processed/pages.json", "r", encoding="utf-8") as f:
    pages = json.load(f)

def save_clause():
    if current_clause is not None:
        current_clause["text"] = current_clause["text"].strip()
        clauses.append(current_clause)

for page in pages:
    for line in page["text"].splitlines():
        line = line.strip()

        if not line:
            continue

        # Detect chapter
        if chapter_pattern.match(line):
            save_clause()
            current_chapter = line
            current_clause = None
            continue

        # Detect numbered section
        match = section_pattern.match(line)

        if match:
            save_clause()

            clause_no = match.group(1)
            heading = match.group(2)

            current_clause = {
                "chunk_id": f"RBI_DL_2025_{len(clauses) + 1:04d}",
                "document_id": "RBI_DL_2025",
                "chapter": current_chapter,
                "clause_no": clause_no,
                "heading": heading,
                "page_start": page["page_number"],
                "text": line
            }

        elif current_clause is not None:
            current_clause["text"] += " " + line

save_clause()

with open("data/processed/clauses.json", "w", encoding="utf-8") as f:
    json.dump(clauses, f, indent=2, ensure_ascii=False)

print(f"Extracted {len(clauses)} clauses.")
