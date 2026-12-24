import json
import numpy as np
from sentence_transformers import SentenceTransformer


with open("data/processed/child_chunks.json", "r", encoding="utf-8") as f:
    children = json.load(f)


model = SentenceTransformer("BAAI/bge-small-en-v1.5")


texts = [child["text"] for child in children]


embeddings = model.encode(
    texts,
    normalize_embeddings=True,
    show_progress_bar=True
)


np.save(
    "data/processed/child_embeddings.npy",
    embeddings
)


print("Child chunks:", len(children))
print("Embedding shape:", embeddings.shape)
print("Embedding dimension:", embeddings.shape[1])