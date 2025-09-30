# import os
# from openai import OpenAI
#
# api_key = os.environ.get("OPENAI_API_KEY")
# print("API key loaded:", bool(api_key))  # True nếu key đọc được
#
# client = OpenAI(api_key=api_key)
#
# try:
#     resp = client.responses.create(
#         model="gpt-3.5-turbo",
#         input="Hi, how are you?"
#     )
#     print("API call success, model replied:", resp.output_text)
# except Exception as e:
#     print("API call failed:", e)

# from qdrant_client import QdrantClient
# client = QdrantClient(host="localhost", port=6333)
# client.delete_collection("rag_collection_pdf")

# from qdrant_client import QdrantClient
# client = QdrantClient(host="localhost", port=6333)
#
# print(client.get_collections())
#
# res = client.count(collection_name="rag_collection_pdf", exact=True)
# print("Số point sau khi restore:", res.count)

import torch
print(torch.version.cuda)
print(torch.cuda.is_available())

