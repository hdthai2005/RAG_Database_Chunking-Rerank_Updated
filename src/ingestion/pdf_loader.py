import os
from typing import List, Dict, Any
from pypdf import PdfReader
from tqdm import tqdm


def load_documents_from_directory(pdf_directory_path: str) -> List[Dict[str, Any]]:
	documents: List[Dict[str, Any]] = []

	if not os.path.isdir(pdf_directory_path):
		print(f"Lỗi: Thư mục '{pdf_directory_path}' không tồn tại.")
		return documents

	pdf_files = [f for f in os.listdir(pdf_directory_path) if f.endswith(".pdf")]

	if not pdf_files:
		print(f"Không tìm thấy tệp PDF nào trong thư mục '{pdf_directory_path}'.")
		return documents

	print(f"Đã tìm thấy {len(pdf_files)} tệp PDF. Bắt đầu xử lý...")

	for filename in tqdm(pdf_files, desc="Đang xử lý các tệp PDF"):
		filepath = os.path.join(pdf_directory_path, filename)
		try:
			reader = PdfReader(filepath)
			for i, page in enumerate(reader.pages):
				text = page.extract_text()
				if text:
					documents.append({
						"page_content": text,
						"metadata": {
							"src": filename,
							"page": i + 1
						}
					})
		except Exception as e:
			print(f"Lỗi khi đọc tệp '{filename}': {e}")

	return documents

if __name__ == "__main__":
	pdf_folder_path = '../../pdfs'
	loaded_documents = load_documents_from_directory(pdf_folder_path)

	if loaded_documents:
		print(f"\nTổng cộng đã tải thành công {len(loaded_documents)} trang từ các tệp PDF.")
		# In ra nội dung của trang đầu tiên để kiểm tra
		for idx, doc in enumerate(loaded_documents):
			print("\nNội dung trang", idx)
			print(loaded_documents[idx]["page_content"])
			print("\nMetadata trang", idx, loaded_documents[idx]["metadata"])
