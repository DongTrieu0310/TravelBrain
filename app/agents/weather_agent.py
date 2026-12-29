from graph.state import TravelState
from services.llm_service import generate_response
from tool.weather_tool import get_weather

SYSTEM_PROMPT = (
    "Bạn là chuyên gia tư vấn thời tiết du lịch. "
    "Luôn trả lời bằng tiếng Việt, ngắn gọn và thực tế. "
    "Chỉ dựa trên dữ liệu thời tiết được cung cấp, không tự bịa số liệu."
)


def weather_agent(state: TravelState) -> dict:
    """Lấy thời tiết điểm đến và đưa ra lời khuyên trang phục/lịch trình."""
    destination = state.get("destination", "")
    raw_weather = get_weather(destination)

    if "error" in raw_weather:
        return {
            "weather_info": {"raw": raw_weather, "summary": "Chưa lấy được dữ liệu thời tiết."},
            "errors": [f"weather_agent: {raw_weather['error']}"],
        }

    prompt = (
        f"Điểm đến: {destination}\n"
        f"Số ngày đi: {state.get('duration', 1)} ngày\n"
        f"Dữ liệu thời tiết hiện tại: {raw_weather}\n\n"
        "Hãy tóm tắt ngắn gọn (3-5 gạch đầu dòng): tình hình thời tiết, "
        "gợi ý trang phục, và lưu ý hoạt động ngoài trời/trong nhà."
    )

    try:
        summary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "weather_info": {
                "raw": raw_weather,
                "summary": summary,
            }
        }
    except Exception as e:
        return {
            "weather_info": {"raw": raw_weather, "summary": "Lỗi khi tóm tắt thời tiết bằng AI."},
            "errors": [f"weather_agent LLM: {e}"],
        }