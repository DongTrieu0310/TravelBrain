from groq import Groq
import json
from config.settings import settings

DEFAULT_SYSTEM_PROMPT = (
    "Bạn là TravelBrain, một trợ lý du lịch AI. "
    "Bạn luôn trả lời bằng tiếng Việt. "
    "Hãy trả lời rõ ràng, ngắn gọn và hữu ích. "
    "Không tự bịa thông tin về chuyến bay, khách sạn hoặc giá cả."
)


def get_groq_client() -> Groq:
    """Tạo client kết nối Groq dựa trên API key trong settings."""
    if not settings.GROQ_API_KEY:
        raise ValueError("Chưa cấu hình GROQ_API_KEY trong file .env")
    return Groq(api_key=settings.GROQ_API_KEY)


def generate_response(prompt: str, system_prompt: str | None = None) -> str:
    """Gửi prompt tới Groq và trả về câu trả lời dạng chuỗi."""
    client = get_groq_client()

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt or DEFAULT_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )

    return response.choices[0].message.content or ""

def generate_json_response(prompt: str, system_prompt: str | None = None) -> dict:
    """Gửi prompt tới Groq và ép AI trả về JSON chuẩn (dict)."""
    client = get_groq_client()

    sys_msg = (
        (system_prompt or DEFAULT_SYSTEM_PROMPT)
        + " Chỉ trả về JSON hợp lệ, không kèm giải thích bên ngoài JSON."
    )

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content or "{}"
    return json.loads(content)