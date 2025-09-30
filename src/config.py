import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMBEDDING_MODEL = "text-embedding-3-small"
GPT_MODEL = "gpt-3.5-turbo"

QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
QDRANT_COLLECTION_NAME = "rag_collection_pdf"

CHUNK_SIZE = 256
CHUNK_OVERLAP = 20

RERANKER_MODEL = "namdp-ptit/ViRanker"
INITIAL_RETRIEVAL_SIZE = 10

PDF_DIR = "../../pdfs"
BACKUP_DIR = ".././backups"