import sys
print("sys.path[0:5] =", sys.path[0:5])

import streamlit as st
from src.retrieval.search import search_qdrant
from src.LLM.generator import generate_response
from src.retrieval.citation import format_citations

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
    top_k = st.slider("Số lượng chunk (top_k)", min_value=1, max_value=10, value=3, step=1)
    st.info("Đây là ứng dụng demo cho phép bạn hỏi đáp về nội dung các tệp PDF đã được nạp vào hệ thống.")

if query := st.chat_input("Hãy đặt câu hỏi của bạn ở đây..."):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.spinner("Đang suy nghĩ..."):
        retrieved_context = search_qdrant(query, top_k=top_k)
        response_text = generate_response(query, retrieved_context)
        citations = format_citations(retrieved_context)

        if citations:
            full_response = f"{response_text}\n\n---\n*{citations}*"
        else:
            full_response = response_text

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    with st.chat_message("assistant"):
        st.markdown(full_response)
