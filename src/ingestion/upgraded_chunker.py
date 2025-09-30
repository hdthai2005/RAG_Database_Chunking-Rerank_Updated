import re
import json
from typing import List, Dict, Any, Callable
from tqdm import tqdm
import numpy as np
from openai import OpenAI
from src.config import OPENAI_API_KEY, EMBEDDING_MODEL, GPT_MODEL

try:
	openai_client = OpenAI(api_key=OPENAI_API_KEY)
except Exception as e:
	print(f"Lỗi khi khởi tạo OpenAI client: {e}")
	print("Vui lòng đặt OPENAI_API_KEY vào biến môi trường.")
	openai_client = None


def clean_text(text: str) -> str:
	"""Làm sạch khoảng trắng thừa trong văn bản."""
	text = re.sub(r'\s+', ' ', text).strip()
	return text

# ==============================================================================
# just for semantic chunking
def get_embeddings(texts: List[str], model: str = EMBEDDING_MODEL) -> List[List[float]]:
	"""Lấy embedding cho một danh sách các đoạn văn bản."""
	if not openai_client:
		raise ConnectionError("OpenAI client chưa được khởi tạo.")
	response = openai_client.embeddings.create(input=texts, model=model)
	return [item.embedding for item in response.data]


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
	"""Tính độ tương đồng cosine giữa hai vector."""
	return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
# just for semantic chunking
# ==============================================================================

def new_fixed_size_chunking(document: Dict[str, Any], chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
	text = clean_text(document["page_content"])
	metadata = document["metadata"]
	chunks: List[Dict[str, Any]] = []
	start_index = 0

	while start_index < len(text):
		end_index = start_index + chunk_size
		chunk_text = text[start_index:end_index]
		chunks.append({"page_content": chunk_text, "metadata": metadata})
		start_index += chunk_size - chunk_overlap

	return chunks


def recursive_character_chunking(document: Dict[str, Any], chunk_size: int, chunk_overlap: int) -> List[Dict[str, Any]]:
	text = clean_text(document["page_content"])
	metadata = document["metadata"]

	separators = ["\n\n", "\n", ". ", " ", ""]

	def _recursive_split(text_to_split: str, current_separators: List[str]) -> List[str]:
		if not text_to_split:
			return []

		if len(text_to_split) < chunk_size:
			return [text_to_split]

		separator = current_separators[0]
		splits = text_to_split.split(separator)

		final_chunks = []
		current_chunk = ""
		for s in splits:
			if len(current_chunk) + len(s) + len(separator) <= chunk_size:
				current_chunk += s + separator
			else:
				if current_chunk:
					final_chunks.append(current_chunk.strip())

				if len(s) > chunk_size:
					final_chunks.extend(_recursive_split(s, current_separators[1:]))
				else:
					current_chunk = s + separator

		if current_chunk:
			final_chunks.append(current_chunk.strip())

		return final_chunks

	text_chunks = _recursive_split(text, separators)
	return [{"page_content": chunk, "metadata": metadata} for chunk in text_chunks if chunk]


def structure_based_chunking(document: Dict[str, Any], **kwargs) -> List[Dict[str, Any]]:
    text = document["page_content"].strip()
    metadata = document["metadata"]

    heading_pattern = re.compile(
	    r'^\s*('
	    r'(Chương|Phần|Mục|Bài|Chapter|Part|Section|Article)\s+[\dIVXLC]+\b([.:])\s*.*|'
	    r'[A-ZÀ-Ỹ\d\s,]+(?=\n)|'
	    r'^\s*[A-ZÀ-Ỹ][\w\s,]+\n'
	    r')\s*$',
	    re.MULTILINE | re.IGNORECASE
    )

    headings = list(heading_pattern.finditer(text))
    if not headings:
        paragraphs = re.split(r'\n\s*\n', text)
        return [{"page_content": clean_text(p), "metadata": metadata} for p in paragraphs if clean_text(p)]

    chunks = []
    start_index = 0

    # Tạo chunk từ đầu văn bản đến tiêu đề đầu tiên
    if headings[0].start() > 0:
         chunk_text = text[start_index:headings[0].start()]
         chunks.append({"page_content": clean_text(chunk_text), "metadata": metadata})

    # Tạo các chunk giữa các tiêu đề
    for i in range(len(headings)):
        start_index = headings[i].start()
        end_index = headings[i+1].start() if i + 1 < len(headings) else len(text)

        chunk_text = text[start_index:end_index]
        chunks.append({"page_content": clean_text(chunk_text), "metadata": metadata})

    return [c for c in chunks if c["page_content"]]


def semantic_chunking(document: Dict[str, Any], similarity_threshold: float = 0.85, **kwargs) -> List[Dict[str, Any]]:
	"""Chia văn bản bằng cách nhóm các câu có ngữ nghĩa tương đồng."""
	text = clean_text(document["page_content"])
	metadata = document["metadata"]

	sentences = re.split(r'(?<=[.?!])\s+', text)
	if not sentences or not any(s.strip() for s in sentences):
		return []

	embeddings = get_embeddings(sentences)

	chunks = []
	current_chunk_sentences = [sentences[0]]

	for i in range(1, len(sentences)):
		similarity = cosine_similarity(embeddings[i], embeddings[i - 1])

		if similarity < similarity_threshold:
			chunks.append(" ".join(current_chunk_sentences))
			current_chunk_sentences = []

		current_chunk_sentences.append(sentences[i])

	if current_chunk_sentences:
		chunks.append(" ".join(current_chunk_sentences))

	return [{"page_content": chunk, "metadata": metadata} for chunk in chunks]


def llm_based_chunking(document: Dict[str, Any], **kwargs) -> List[Dict[str, Any]]:
	"""Sử dụng LLM để xác định các điểm chia văn bản một cách thông minh."""
	text = clean_text(document["page_content"])
	metadata = document["metadata"]

	if not openai_client:
		raise ConnectionError("OpenAI client chưa được khởi tạo.")

	prompt = f"""
    Bạn là một chuyên gia phân tích và phân đoạn văn bản. Nhiệm vụ của bạn là chia văn bản sau đây thành một danh sách các chunk mạch lạc, độc lập về mặt ngữ nghĩa.
    Mỗi chunk nên bao hàm một chủ đề hoặc một ý tưởng riêng biệt.

    Hãy trả về KẾT QUẢ DUY NHẤT là một đối tượng JSON hợp lệ có một khóa là "chunks", giá trị của khóa này là một danh sách các chuỗi (list of strings).
    KHÔNG thêm bất kỳ lời giải thích hay lời nói đầu nào.

    Văn bản cần phân đoạn:
    ---
    {text}
    ---
    """

	try:
		response = openai_client.chat.completions.create(
			model=GPT_MODEL,
			messages=[{"role": "user", "content": prompt}],
			response_format={"type": "json_object"},
			temperature=0
		)
		response_text = response.choices[0].message.content
		chunks_data = json.loads(response_text)
		text_chunks = chunks_data.get("chunks", [])
		return [{"page_content": chunk, "metadata": metadata} for chunk in text_chunks]
	except Exception as e:
		print(f"Lỗi khi thực hiện LLM-based chunking: {e}")
		return [{"page_content": text, "metadata": metadata}]


def chunk_documents(
		documents: List[Dict[str, Any]],
		strategy: str = "fixed_size",
		**kwargs
) -> List[Dict[str, Any]]:
	"""
	Hàm chính để phân đoạn một danh sách tài liệu bằng chiến lược được chọn.
	"""
	strategies: Dict[str, Callable[..., List[Dict[str, Any]]]] = {
		"fixed_size": new_fixed_size_chunking,
		"recursive": recursive_character_chunking,
		"structure": structure_based_chunking,
		"semantic": semantic_chunking,
		"llm": llm_based_chunking,
	}

	if strategy not in strategies:
		raise ValueError(f"Chiến lược '{strategy}' không hợp lệ. Vui lòng chọn từ: {list(strategies.keys())}")

	chunking_function = strategies[strategy]

	all_chunks: List[Dict[str, Any]] = []
	for doc in tqdm(documents, desc=f"Đang phân đoạn văn bản theo chiến lược '{strategy}'"):
		chunks = chunking_function(doc, **kwargs)
		all_chunks.extend(chunks)
	return all_chunks


if __name__ == "__main__":
	sample_documents = [
		{
			"page_content": """
Trí tuệ nhân tạo (AI) là một lĩnh vực của khoa học máy tính tập trung vào việc tạo ra các hệ thống thông minh. 
Các hệ thống này có khả năng học hỏi, suy luận, nhận dạng mẫu và hiểu ngôn ngữ tự nhiên. AI đang thay đổi thế giới.

Các ứng dụng chính của AI bao gồm xe tự lái, trợ lý ảo, chẩn đoán y tế và phân tích tài chính. Sự phát triển của học sâu (deep learning) đã thúc đẩy những tiến bộ vượt bậc trong lĩnh vực này.
            """,
			"metadata": {"src": "ai_intro.pdf", "page": 1}
		},
		{
			"page_content": """
Học máy là một nhánh quan trọng của AI. Thay vì được lập trình một cách rõ ràng, các mô hình học máy học hỏi từ dữ liệu. 

Có ba loại học máy chính: học có giám sát, học không giám sát và học tăng cường. Mỗi loại có ứng dụng riêng biệt và mạnh mẽ trong các bối cảnh khác nhau. Học có giám sát yêu cầu dữ liệu được gán nhãn, trong khi học không giám sát thì không.
            """,
			"metadata": {"src": "machine_learning.pdf", "page": 5}
		}
	]

	print("=" * 80)
	print("Bắt đầu thử nghiệm các chiến lược chunking...")
	print("=" * 80)

	# --- Ví dụ 1: Fixed Size Chunking ---
	print("\n--- 1. CHIẾN LƯỢC: Fixed Size Chunking ---\n")
	fixed_chunks = chunk_documents(
		sample_documents,
		strategy="fixed_size",
		chunk_size=150,
		chunk_overlap=30
	)
	print(f"Đã tạo {len(fixed_chunks)} chunks.")
	print(json.dumps(fixed_chunks[0], indent=2, ensure_ascii=False))

	# --- Ví dụ 2: Recursive Chunking (ĐÃ BỔ SUNG) ---
	print("\n--- 2. CHIẾN LƯỢC: Recursive Chunking ---\n")
	recursive_chunks = chunk_documents(
		sample_documents,
		strategy="recursive",
		chunk_size=150,
		chunk_overlap=30
	)
	print(f"Đã tạo {len(recursive_chunks)} chunks.")
	print(json.dumps(recursive_chunks[0], indent=2, ensure_ascii=False))

	# --- Ví dụ 3: Structure-based Chunking ---
	print("\n--- 3. CHIẾN LƯỢC: Structure-based Chunking (theo đoạn văn) ---\n")
	structure_chunks = chunk_documents(sample_documents, strategy="structure")
	print(f"Đã tạo {len(structure_chunks)} chunks.")
	print(json.dumps(structure_chunks[0], indent=2, ensure_ascii=False))

	# --- Các ví dụ nâng cao (yêu cầu API key) ---
	if openai_client:
		# --- Ví dụ 4: Semantic Chunking ---
		print("\n--- 4. CHIẾN LƯỢC: Semantic Chunking ---\n")
		semantic_chunks = chunk_documents(
			sample_documents,
			strategy="semantic",
			similarity_threshold=0.6  # Ngưỡng thấp hơn để dễ chia hơn
		)
		print(f"Đã tạo {len(semantic_chunks)} chunks.")
		for chunk in semantic_chunks:
			print(json.dumps(chunk, indent=2, ensure_ascii=False))

		# --- Ví dụ 5: LLM-based Chunking ---
		print("\n--- 5. CHIẾN LƯỢC: LLM-based Chunking ---\n")
		llm_chunks = chunk_documents(sample_documents, strategy="llm")
		print(f"Đã tạo {len(llm_chunks)} chunks.")
		for chunk in llm_chunks:
			print(json.dumps(chunk, indent=2, ensure_ascii=False))
	else:
		print("\nBỏ qua Semantic và LLM-based chunking vì thiếu OPENAI_API_KEY.")
