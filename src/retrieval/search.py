from openai import OpenAI
from qdrant_client import QdrantClient
from typing import List, Dict, Any

from src.config import (
    OPENAI_API_KEY, EMBEDDING_MODEL, QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION_NAME
)

def search_qdrant(query: str, top_k: int) -> List[Dict[str, Any]]:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)
    qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    query_vector = openai_client.embeddings.create(
        input=[query],
        model=EMBEDDING_MODEL
    ).data[0].embedding

    search_results = qdrant_client.search(
        collection_name=QDRANT_COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k,
        with_payload=True
    )

    results: List[Dict[str, Any]] = []
    for hit in search_results:
        results.append({
            "payload": hit.payload,
            "score": hit.score
        })

    return results

if __name__ == "__main__":
    print("đây là file search.py")