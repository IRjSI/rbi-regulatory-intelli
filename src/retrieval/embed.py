import json
import numpy as np
from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer("BAAI/bge-small-en-v1.5")


with open("data/processed/clauses.json", "r", encoding="utf-8") as f:
    doc = json.load(f)

texts = [clause["text"] for clause in doc]

embeddings = embedding_model.encode(
    texts,
    normalize_embeddings=True,
    show_progress_bar=True
)

np.save("data/processed/embeddings.npy", embeddings)

print("Shape: ", embeddings.shape)