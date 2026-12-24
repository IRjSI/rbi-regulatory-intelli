import os
import json
import numpy as np
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv()


with open("data/processed/child_chunks.json", "r", encoding="utf-8") as f:
    children = json.load(f)


pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index_name = "rbi-regulations-children"

embeddings = np.load("data/processed/child_embeddings.npy")

vectors = []

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

index = pc.Index(index_name)


for i, child in enumerate(children):
    
    vectors.append({
        "id": child["child_id"],
        "values": embeddings[i].tolist(),
        "metadata": {
            "parent_id": child["parent_id"],
            "document_id": child["document_id"],
            "chapter": child["chapter"],
            "clause_no": child["clause_no"],
            "subclause": child["subclause"] or "",
            "heading": child["heading"],
            "page_start": child["page_start"],
            "status": child["status"],
            "doc_type": child["doc_type"],
            "text": child["text"]
        }
    })

for i in range(0, len(vectors), 100):
    index.upsert(vectors=vectors[i : i + 100])

print(f"Uploaded {len(vectors)} child chunks.")

stats = index.describe_index_stats()

print(stats)