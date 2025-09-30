import argparse
from qdrant_client import QdrantClient

from src.config import (
    QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION_NAME
)

def inspect_qdrant(collection_name: str):
    client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    collections = client.get_collections()
    print("📂 Collections hiện có trong Qdrant:")
    for col in collections.collections:
        print(f" - {col.name}")

    try:
        info = client.get_collection(collection_name)
        print(f"\nℹ️ Thông tin collection '{collection_name}':")
        print(info)
    except Exception as e:
        print(f"\n⚠️ Không thể lấy info collection '{collection_name}': {e}")
        return

    try:
        count = client.count(collection_name, exact=True)
        print(f"\n📊 Collection '{collection_name}' có {count.count} points.")
    except Exception as e:
        print(f"\n⚠️ Không thể đếm points: {e}")

    try:
        points, next_page = client.scroll(
            collection_name=collection_name,
            limit=13,
            with_payload=True,
            with_vectors=False
        )
        print(f"\n🔎 5 points mẫu trong '{collection_name}':")
        for p in points:
            text = p.payload.get("text", "")[:256]
            print(f" - id: {p.id}, text: {text}...")
    except Exception as e:
        print(f"\n⚠️ Không thể scroll points: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect Qdrant collections and data")
    parser.add_argument("--collection", type=str, default=QDRANT_COLLECTION_NAME,
                        help="Tên collection cần kiểm tra")
    args = parser.parse_args()

    inspect_qdrant(args.collection)
