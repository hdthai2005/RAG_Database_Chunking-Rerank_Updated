from FlagEmbedding import FlagReranker
from typing import List, Dict, Any
from src.config import RERANKER_MODEL

try:
    reranker = FlagReranker(RERANKER_MODEL, use_fp16=True)
    print("Reranker model loaded successfully.")
except Exception as e:
    print(f"Error loading reranker model: {e}")
    reranker = None


def rerank_documents(query: str, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not reranker or not documents:
        return documents

    pairs = []
    for doc in documents:
        text = doc.get("payload", {}).get("text", "")
        if text:  # chỉ thêm nếu có text
            pairs.append([query, text])
        else:
            pairs.append([query, ""])

    try:
        scores = reranker.compute_score(pairs)
    except Exception as e:
        print(f"Error during reranking: {e}")
        return documents

    for i, doc in enumerate(documents):
        doc["rerank_score"] = float(scores[i]) if i < len(scores) else 0.0

    sorted_documents = sorted(documents, key=lambda x: x.get("rerank_score", 0.0), reverse=True)

    return sorted_documents

if __name__ == "__main__":
    query = "Hiệu suất cổ phiếu của Apple trong năm 2024"

    documents = [
        {"payload": {"text": "Cổ phiếu Apple đã tăng 5% trong năm 2024 nhờ doanh số iPhone mạnh mẽ."}},
        {"payload": {"text": "Tesla đã công bố mẫu xe tải điện mới."}},
        {"payload": {"text": "Microsoft đã phát hành phiên bản Windows mới."}},
        {"payload": {"text": "Trong năm 2024, Apple báo cáo lợi nhuận hàng quý kỷ lục."}},
    ]

    print(f"\n🔍 Query: {query}\n")

    ranked_docs = rerank_documents(query, documents)

    print("📊 Top reranked documents:")
    for idx, doc in enumerate(ranked_docs, 1):
        print(f"{idx}. Score = {doc['rerank_score']:.4f}")
        print(f"   Text  = {doc['payload']['text']}\n")
