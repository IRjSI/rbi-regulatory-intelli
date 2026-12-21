import pymupdf
import json

doc = pymupdf.open(
    "data/raw/RBI_digital_lending_direction_2025.PDF"
)

pages = []

for page_num, page in enumerate(doc):
    pages.append({
        "page_number": page_num + 1,
        "text": page.get_text("text")
    })

with open("data/processed/pages.json", "w", encoding="utf-8") as f:
    json.dump(pages, f, indent=4, ensure_ascii=False)

print(f"Extracted {len(pages)} pages")