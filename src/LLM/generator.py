from openai import OpenAI
from typing import List, Dict, Any

from src.config import OPENAI_API_KEY, GPT_MODEL

def generate_response(query: str, context_chunks: List[Dict[str, Any]]) -> str:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

    formatted_context = "\n\n---\n\n".join(
        [chunk["payload"].get("text", "") for chunk in context_chunks]
    )

    # system_prompt = """
    # Bạn là một trợ lý hữu ích. Hãy trả lời câu hỏi của người dùng dựa trên NGỮ CẢNH được cung cấp.
    # Nếu ngữ cảnh không trực tiếp chứa câu trả lời, hãy nói rõ là "Tài liệu không đề cập trực tiếp",
    # nhưng bạn có thể đưa ra câu trả lời ngắn gọn dựa trên những gì gần nhất trong ngữ cảnh.
    # """

    system_prompt = """
    Bạn là một trợ lý AI có khả năng truy xuất thông tin. 
    Hãy đọc kỹ NGỮ CẢNH được cung cấp và:
    - Kết hợp giữa dữ kiện trong ngữ cảnh và kiến thức tổng quát của bạn để trả lời tự nhiên, mạch lạc.
    - Nếu ngữ cảnh có phần gợi ý hoặc liên quan gián tiếp, bạn được phép diễn giải và suy luận nhẹ để hoàn thiện câu trả lời.
    - Nếu không có thông tin nào liên quan, hãy nói: "Ngữ cảnh không đề cập đến vấn đề này."
    - Nếu người hỏi hỏi nhiều câu hỏi, hãy trả lời đầy đủ từng câu một cách rõ ràng.
    - Tránh trả lời quá cứng nhắc hoặc chỉ lặp lại ngữ cảnh; hãy viết như đang giải thích cho người đọc hiểu rõ nhất.
    """

    user_prompt = f"""
    Ngữ cảnh:
    {formatted_context}

    ---
    Câu hỏi: {query}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        response = openai_client.chat.completions.create(
            model=GPT_MODEL,
            messages=messages,
            temperature=1.0,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Lỗi khi gọi API của OpenAI: {e}")
        return "Đã xảy ra lỗi khi tạo câu trả lời."
