import argparse
import uuid
from openai import OpenAI
from qdrant_client import QdrantClient, models
from tqdm import tqdm

from src.config import (
	OPENAI_API_KEY, EMBEDDING_MODEL, QDRANT_HOST, QDRANT_PORT,
	QDRANT_COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP, PDF_DIR
)
from src.ingestion.pdf_loader import load_documents_from_directory
# from src.ingestion.chunker import chunk_documents
from src.ingestion.upgraded_chunker import chunk_documents

def get_embedding(text: str, client: OpenAI, model: str = EMBEDDING_MODEL) -> list[float]:
	response = client.embeddings.create(input=[text], model=model)
	return response.data[0].embedding

def main(pdf_dir: str):
	openai_client = OpenAI(api_key=OPENAI_API_KEY)
	qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

	try:
		qdrant_client.recreate_collection(
			collection_name=QDRANT_COLLECTION_NAME,
			vectors_config=models.VectorParams(
				size=1536,
				distance=models.Distance.COSINE
			)
		)
		print(f"Collection '{QDRANT_COLLECTION_NAME}' đã được tạo mới.")
	except Exception as e:
		print(f"Không thể tạo mới collection: {e}. Có thể nó đã tồn tại.")

	documents = load_documents_from_directory(pdf_dir)
	chunks = chunk_documents(
		documents,
		strategy="llm",
		chunk_size=CHUNK_SIZE,
		chunk_overlap=CHUNK_OVERLAP
	)

	batch_size = 100
	for i in tqdm(range(0, len(chunks), batch_size), desc="Đang tạo embedding và upsert"):
		batch_chunks = chunks[i:i + batch_size]
		texts_to_embed = [chunk["page_content"] for chunk in batch_chunks]

		try:
			embeddings_response = openai_client.embeddings.create(
				input=texts_to_embed,
				model=EMBEDDING_MODEL
			)
			embeddings = [item.embedding for item in embeddings_response.data]
		except Exception as e:
			print(f"Lỗi khi tạo embedding cho batch {i // batch_size}: {e}")
			continue

		points_to_upsert = []
		for j, chunk in enumerate(batch_chunks):
			point = models.PointStruct(
				id=str(uuid.uuid4()),
				vector=embeddings[j],
				payload={
					"text": chunk["page_content"],
					"metadata": chunk["metadata"]
				}
			)
			points_to_upsert.append(point)

		qdrant_client.upsert(
			collection_name=QDRANT_COLLECTION_NAME,
			points=points_to_upsert,
			wait=True
		)

	print("Quy trình nạp dữ liệu hoàn tất.")


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Nạp dữ liệu PDF vào Qdrant.")
	parser.add_argument("--pdf_dir", type=str, default=PDF_DIR, help="Thư mục chứa các tệp PDF.")
	args = parser.parse_args()
	main(args.pdf_dir)
