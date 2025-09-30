import streamlit as st
from src.retrieval.search import search_qdrant
from src.LLM.generator import generate_response
from src.retrieval.citation import format_citations
from src.retrieval.reranker import rerank_documents
from src.config import INITIAL_RETRIEVAL_SIZE

st.set_page_config(page_title="RAG PDF Chatbot", layout="wide")
st.title("Hỏi-Đáp Tài liệu PDF với RAG")
st.markdown("---")

if "messages" not in st.session_state:
	st.session_state.messages = []

for message in st.session_state.messages:
	with st.chat_message(message["role"]):
		st.markdown(message["content"])

with st.sidebar:
	st.header("Cấu hình")
	final_top_k = st.slider(
		"Số lượng chunk cuối cùng cho LLM (top_k)",
		min_value=3,
		max_value=INITIAL_RETRIEVAL_SIZE,
		value=3,
		step=1
	)
	st.info("Hệ thống sẽ truy xuất, xếp hạng lại, sau đó chọn ra số lượng chunk tốt nhất để trả lời.")

if query := st.chat_input("Hãy đặt câu hỏi của bạn ở đây..."):
	st.session_state.messages.append({"role": "user", "content": query})
	with st.chat_message("user"):
		st.markdown(query)

	with st.spinner("Đang tìm kiếm và xếp hạng lại..."):
		initial_context = search_qdrant(query, top_k=INITIAL_RETRIEVAL_SIZE)
		reranked_context = rerank_documents(query, initial_context)
		final_context = reranked_context[:final_top_k]
		response_text = generate_response(query, final_context)
		citations = format_citations(final_context)

		if citations:
			full_response = f"{response_text}\n\n---\n*{citations}*"
		else:
			full_response = response_text

	st.session_state.messages.append({"role": "assistant", "content": full_response})
	with st.chat_message("assistant"):
		st.markdown(full_response)
