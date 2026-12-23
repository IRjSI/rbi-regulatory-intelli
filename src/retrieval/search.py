import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("rbi-regulations")

model = SentenceTransformer("BAAI/bge-small-en-v1.5")


def retrieve_dense(query, top_k=5, filters=None):

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    query_params = {
        "vector": query_embedding,
        "top_k": top_k,
        "include_metadata": True
    }

    if filters:
        query_params["filter"] = filters

    results = index.query(**query_params)

    dense_ranking = [match["id"] for match in results["matches"]]

    return dense_ranking