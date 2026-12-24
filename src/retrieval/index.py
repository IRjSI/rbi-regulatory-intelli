import os
import json
import numpy as np
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

load_dotenv()


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    clauses = json.load(f)


pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index_name = "rbi-regulations"

embeddings = np.load("data/processed/embeddings.npy")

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

for i, clause in enumerate(clauses):
    vectors.append({
        "id": clause["chunk_id"],
        "values": embeddings[i].tolist(),
        "metadata": {
            "document_id": clause["document_id"],
            "chapter": clause["chapter"],
            "clause_no": clause["clause_no"],
            "text": clause["text"],
            "doc_type": "master_direction",
            "status": "current"
        }
    })


for i in range(0, len(vectors), 100):
    index.upsert(vectors=vectors[i : i + 100])

print(f"Uploaded {len(vectors)} clauses.")
