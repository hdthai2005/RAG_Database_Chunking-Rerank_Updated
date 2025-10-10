# RAG_Database_Chunking-Rerank_Updated

This repository presents a manually constructed **Retrieval-Augmented Generation (RAG)** framework that integrates document chunking, selective retrieval, vector database management, reranking mechanisms, and an interactive user interface built with **Streamlit**. Approximately 90% of the system is implemented manually to ensure interpretability, control, and reproducibility across all stages of the pipeline.

---

## Overview

The system combines several core components:

- **Retrieval-Augmented Generation (RAG):** Modular pipeline for document retrieval and LLM-based response generation.  
- **Qdrant Vector Database:** Manages embeddings and supports similarity-based retrieval.  
- **OpenAI API Integration:** Provides embeddings and generative inference.  
- **Chunking, Comparison, and Selectivity:** Implements multiple chunking strategies with comparative evaluation to identify optimal segmentation schemes.  
- **Reranking Framework:** Enables comparative evaluation between ranked and unranked retrieval pipelines.  
- **Streamlit UI:** Provides an interactive web interface for testing, visualization, and comparative analysis of system outputs.

This design emphasizes transparency, controlled experimentation, and user accessibility through an integrated front-end.

---

## Demo

A demonstration video showcasing the complete system workflow and the Streamlit interface is available on YouTube:

🔗 **[Watch the Demo Here](https://youtu.be/vTT23Kk2YxQ)**



---

## Chunking and reranking comparation and selectivity
<img width="1433" height="788" alt="image" src="https://github.com/user-attachments/assets/bbdc79f5-8614-4d8c-9ee3-ac5ca6402c8c" />

<img width="1200" height="380" alt="image" src="https://github.com/user-attachments/assets/6a719c7d-bb85-430f-b744-4dfc8af87de1" />

I select the most appropriate chunking algorithm (by calculating the point in grade 100) and then add the reranker - continue too compare before & after reranking

---

## System Architecture

User Query (via Streamlit UI)
↓
Document Retrieval (Qdrant)
↓
[Optional] Reranking Module
↓
Prompt Construction
↓
LLM (OpenAI API)
↓
Answer Generation
↓
Visualization / Output (Streamlit)

yaml
Copy code

- The **retriever** fetches relevant document chunks from the vector database.  
- The **reranker** optionally reorders retrieved items for contextual precision.  
- The **prompt builder** composes a contextually rich input for the LLM.  
- The **generator** produces the final response.  
- The **Streamlit interface** allows users to input queries, view retrieved results, compare reranker performance, and visualize evaluation outcomes.

---

## Main Components

- **Chunking Module:**  
  Implements both fixed and adaptive chunking with variable size and overlap, accompanied by a selection mechanism for optimal segmentation.

- **Vector Store (Qdrant):**  
  Stores and indexes embeddings for semantic search and retrieval, supporting metadata-based filtering.

- **Reranker Module:**  
  Scores and reorders retrieved items to enhance context relevance. Can be toggled to compare ranked vs. baseline retrieval.

- **Generation Module (OpenAI API):**  
  Assembles the final prompt and generates a context-informed response using an LLM.

- **Streamlit Interface:**  
  Enables direct interaction with the RAG pipeline, providing visualization of chunking, retrieval scores, reranked results, and generated responses.

- **Evaluation Utilities:**  
  Facilitate side-by-side comparison of configurations and quantitative analysis of retrieval and generation quality.

---

## Research Objectives

1. Evaluate the impact of chunking strategies on retrieval and generative performance.  
2. Quantify differences between reranked and non-reranked outputs.  
3. Explore trade-offs between accuracy, latency, and model complexity.  
4. Provide a reproducible platform combining backend experimentation with a user-friendly interface.

---

## Key Characteristics

- Transparent, modular RAG pipeline.  
- Integration of Streamlit UI for visualization and interaction.  
- Configurable chunking, retrieval, and reranking parameters.  
- Reproducible experiments supporting both qualitative and quantitative evaluation.  
- Full interpretability through handcrafted implementations.

---

## Future Extensions

- Integration of neural rerankers (e.g., BERT, cross-encoders).  
- Support for additional embedding and LLM providers.  
- Enhanced visualization dashboards within Streamlit.  
- Advanced semantic chunking using adaptive segmentation.  
- Domain-specific evaluation and benchmarking modules.

---

## Citation

If you use or reference this work in academic or applied research, please cite as:

@software{RAG_Database_Chunking_Rerank_2025,
author = {Thai, H.D.},
title = {RAG_Database_Chunking-Rerank_Updated},
year = {2025},
url = {https://github.com/hdthai2005/RAG_Database_Chunking-Rerank_Updated},
note = {Retrieval-Augmented Generation system with handcrafted chunking, reranking, and Streamlit UI.}
}

yaml
Copy code

---

## License

This project is released under the **MIT License**, unless otherwise specified.
