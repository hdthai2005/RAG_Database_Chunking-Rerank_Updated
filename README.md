# RAG_Database_Chunking-Rerank_Updated

This repository implements a Retrieval-Augmented Generation (RAG) system with a strong emphasis on transparency, modularity, and empirical comparison. Most components are handcrafted so that the internal mechanisms are visible and tunable.

---

## Table of Contents

1. [Introduction](#introduction)  
2. [Architecture & Workflow](#architecture--workflow)  
3. [Core Components](#core-components)  
4. [Getting Started](#getting-started)  
5. [Configuration & Parameters](#configuration--parameters)  
6. [Experimental Protocol](#experimental-protocol)  
7. [Future Work & Extensions](#future-work--extensions)  
8. [Contributing](#contributing)  
9. [License](#license)  

---

## Introduction

This project aims to build a RAG system comprising:

- Document chunking strategies with comparative / selective logic  
- Vector database (Qdrant) for embedding storage and similarity search  
- OpenAI-powered embeddings and generative model  
- Reranking module and a framework to compare setups with vs. without a reranker  

By building nearly all modules manually, we preserve full interpretability and flexibility for experimentation.

---

## Architecture & Workflow

User Query
↓
Retrieval (Qdrant)
↓
[Optional] Reranking
↓
Prompt Construction
↓
LLM Inference (OpenAI)
↓
Answer Generation

sql
Copy code

- **Retrieval**: select top-K candidate chunks via nearest-neighbor search  
- **Reranking (optional)**: reorder the retrieved chunks using a reranker model or scoring function  
- **Prompt Construction**: select chunks to include in prompt context  
- **Generation**: query the LLM to produce the final answer  

---

## Core Components

- **Chunker & Selectivity Module**  
  Multiple chunking strategies are provided (varying size, overlap, heuristic filters). The selectivity logic allows comparing which chunking approach works best on a dataset.

- **Embedding & Vector Indexing (Qdrant)**  
  Chunks are embedded (using OpenAI embeddings or alternative methods) and stored in a Qdrant collection with relevant metadata. Supports vector search with filtering and custom distance metrics.

- **Reranker Module**  
  A reranker component ranks the retrieved chunks. The pipeline supports bypassing this step to compare performance.

- **Prompt Builder & LLM Interface**  
  Assembles the prompt from the top-ranked (or raw) chunks and invokes OpenAI’s LLM for the final answer. Interfaces are modular to allow substitution with other LLMs.

- **Evaluation & Comparison**  
  Scripts and utilities to compare the performance (e.g. retrieval quality, answer quality, latency) between configurations (with reranker vs without, different chunking strategies, etc.).

---

## Getting Started

1. Clone this repository:

   ```bash
   git clone https://github.com/hdthai2005/RAG_Database_Chunking-Rerank_Updated.git
   cd RAG_Database_Chunking-Rerank_Updated
Create and activate a virtual environment:

bash
Copy code
python -m venv venv
source venv/bin/activate     # on Unix/macOS
# or: venv\Scripts\activate  # on Windows
Install dependencies:

bash
Copy code
pip install -r requirements.txt
Set required environment variables:

bash
Copy code
export OPENAI_API_KEY="your_api_key"
export QDRANT_URL="http://localhost:6333"
# If your Qdrant instance uses an API key, set QDRANT_API_KEY as well
Launch Qdrant (e.g. via Docker):

bash
Copy code
docker run -p 6333:6333 -v qdrant_storage:/qdrant/storage -d qdrant/qdrant
Index your document collection:

bash
Copy code
python scripts/index_documents.py --data ./data/corpus --chunk-size 800 --overlap 100
Execute a query:

bash
Copy code
python scripts/query.py --query "What is RAG?" --top-k 10 --use-reranker true
Compare reranker vs baseline:

bash
Copy code
python scripts/compare_rerank_vs_baseline.py --testset ./data/test_questions.json
Configuration & Parameters
You can tune:

Chunk size and overlap

Number of retrieved candidates (top-K)

Embedding model / provider

Qdrant collection parameters (distance metric, shards, filter keys)

Reranker scoring function / model

Prompt context window or selection strategy

Experimental Protocol
To evaluate and compare configurations:

Select a test set of queries / questions.

Run retrieval + generation in both configurations:

With reranker

Without reranker

Compare metrics such as relevance, answer accuracy, latency, resource use.

Repeat for different chunking strategies, embedding models, reranker designs.

Document results, analyze tradeoffs (e.g. improved accuracy vs added latency).

Future Work & Extensions
Integrate neural rerankers (e.g. cross-encoders, BERT-based)

Support alternative embedding / LLM providers

Develop a lightweight UI or web interface for interactive querying

Add dashboards or automatic visualization of performance metrics

Enhance chunking strategies using semantic / dynamic chunking

Contributing
Contributions are welcome. You may:

Propose improvements or alternative reranker models

Add new chunking heuristics or selection strategies

Improve evaluation scripts or metrics

Provide integration with other systems

Please open an issue or submit a pull request.

License
This project is licensed under the MIT License (or your chosen license). Add a LICENSE file if not already present.

r
Copy code

Nếu bạn gửi mình **cấu trúc file / folder** chính của repo (tên scripts, modules), mình có thể cá nhân hóa README này để phù hợp hoàn toàn với repo của bạn. Bạn muốn mình làm thế không?
::contentReference[oaicite:0]{index=0}
