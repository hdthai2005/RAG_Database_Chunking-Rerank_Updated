from typing import List, Dict, Any

def format_citations(retrieved_docs: List[Dict[str, Any]]) -> str:
    if not retrieved_docs:
        return ""

    citations: set[str] = set()
    for doc in retrieved_docs:
        metadata = doc.get("payload", {}).get("metadata", {})
        src = metadata.get("src")
        page = metadata.get("page")
        if src and page:
            citations.add(f"{src} (Trang {page})")

    if not citations:
        return ""

    return "Nguồn: " + ", ".join(sorted(citations))
