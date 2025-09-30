import re
from typing import List, Dict, Any
from tqdm import tqdm


def clean_text(text: str) -> str:
	text = re.sub(r'\s+', ' ', text).strip()
	return text


def fixed_size_chunking(document: Dict[str, Any], chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
	text = clean_text(document["page_content"])
	metadata = document["metadata"]

	chunks: List[Dict[str, Any]] = []
	start_index = 0

	while start_index < len(text):
		end_index = start_index + chunk_size
		chunk_text = text[start_index:end_index]

		chunks.append({
			"page_content": chunk_text,
			"metadata": metadata
		})

		start_index += chunk_size - chunk_overlap

	return chunks


def chunk_documents(documents: List[Dict[str, Any]], chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
	all_chunks: List[Dict[str, Any]] = []
	for doc in tqdm(documents, desc="Đang phân đoạn văn bản"):
		chunks = fixed_size_chunking(doc, chunk_size, chunk_overlap)
		all_chunks.extend(chunks)
	return all_chunks


if __name__ == "__main__":
	sample_documents = [
		{
			"page_content": " Trí tuệ nhân tạo (AI)  là một lĩnh vực của khoa học máy tính tập trung vào việc tạo ra các hệ thống thông minh. Các hệ thống     này có khả năng học hỏi,                     suy luận, nhận dạng mẫu và hiểu ngôn ngữ tự nhiên. AI đang thay đổi thế giới.         ",
			"metadata": {"src": "ai_intro.pdf", "page": 1}
		},
		{
			"page_content": "Học     máy là một nhánh quan     trọng của AI. Thay    vì được lập    trình một cách rõ ràng, các mô hình học máy học hỏi   từ dữ liệu. Có ba loại học máy    chính: học có giám sát, học không giám sát và học tăng cường. Mỗi loại có ứng dụng riêng.",
			"metadata": {"src": "machine_learning.pdf", "page": 5}
		}
	]

	CHUNK_SIZE = 100
	CHUNK_OVERLAP = 20

	print(f"Bắt đầu phân đoạn {len(sample_documents)} tài liệu...")

	final_chunks = chunk_documents(sample_documents, CHUNK_SIZE, CHUNK_OVERLAP)

	print(f"\nĐã tạo thành công {len(final_chunks)} chunks.")
	print("-" * 50)

	import json

	for i, chunk in enumerate(final_chunks[:4]):  # In 4 chunk đầu tiên
		print(f"--- Chunk {i + 1} ---")
		print(json.dumps(chunk, indent=2, ensure_ascii=False))
		print()

