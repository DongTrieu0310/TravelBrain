
import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Không tìm thấy GROQ_API_KEY trong file .env")

client = Groq(api_key=api_key)


def generate_response(prompt: str) -> str:
    """
    Gửi yêu cầu đến mô hình AI và nhận phản hồi tiếng Việt.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "Bạn là TravelBrain, một trợ lý du lịch AI. "
                    "Bạn luôn trả lời bằng tiếng Việt. "
                    "Hãy trả lời rõ ràng, ngắn gọn và hữu ích. "
                    "Không tự bịa thông tin về chuyến bay, khách sạn "
                    "hoặc giá cả."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content
