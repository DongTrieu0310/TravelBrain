from graph.state import TravelState
from services.llm_service import generate_response

SYSTEM_PROMPT = (
    "Bạn là TravelBrain — chuyên gia lập lịch trình du lịch tổng thể. "
    "Luôn trả lời bằng tiếng Việt, trình bày rõ ràng theo Markdown. "
    "Chỉ sử dụng thông tin được cung cấp từ các chuyên viên khác và bảng ngân sách; "
    "không tự bịa giá vé máy bay hay giá phòng chính xác."
)


def itinerary_agent(state: TravelState) -> dict:
    """Tổng hợp kết quả của 5 agent trước thành lịch trình du lịch theo từng ngày."""
    duration = state.get("duration", 1)
    budget_plan = state.get("budget_plan", {})
    allocation = budget_plan.get("allocation", {})

    destination_summary = state.get("destination_info", {}).get("summary", "Chưa có dữ liệu.")
    weather_summary = state.get("weather_info", {}).get("summary", "Chưa có dữ liệu.")
    flight_summary = state.get("flight_info", {}).get("summary", "Chưa có dữ liệu.")
    hotel_summary = state.get("hotel_info", {}).get("summary", "Chưa có dữ liệu.")
    activity_summary = state.get("activity_info", {}).get("summary", "Chưa có dữ liệu.")

    prompt = (
        f"Hãy lập lịch trình du lịch chi tiết dựa trên toàn bộ thông tin sau:\n\n"
        f"- Hành trình: {state.get('departure')} -> {state.get('destination')}\n"
        f"- Thời lượng: {duration} ngày ({budget_plan.get('nights', 0)} đêm)\n"
        f"- Tổng ngân sách: {budget_plan.get('total_budget', 0):,} VND\n"
        f"- Sở thích: {state.get('preferences') or 'Không ghi rõ'}\n\n"
        f"### Phân bổ ngân sách cố định (giữ nguyên đúng các con số này):\n"
        f"- Di chuyển: {allocation.get('transport', 0):,} VND\n"
        f"- Khách sạn: {allocation.get('hotel', 0):,} VND\n"
        f"- Ăn uống: {allocation.get('food', 0):,} VND\n"
        f"- Tham quan/Hoạt động: {allocation.get('activities', 0):,} VND\n"
        f"- Dự phòng: {allocation.get('reserve', 0):,} VND\n\n"
        f"### Thông tin điểm đến:\n{destination_summary}\n\n"
        f"### Thời tiết:\n{weather_summary}\n\n"
        f"### Chuyến bay:\n{flight_summary}\n\n"
        f"### Khách sạn:\n{hotel_summary}\n\n"
        f"### Hoạt động & Ẩm thực:\n{activity_summary}\n\n"
        "Yêu cầu định dạng đầu ra (Markdown tiếng Việt):\n"
        "1. Tóm tắt chuyến đi & lưu ý thời tiết\n"
        "2. Phương án di chuyển & lưu trú\n"
        f"3. Lịch trình chi tiết từ Ngày 1 đến Ngày {duration} (Sáng / Trưa / Chiều / Tối)\n"
        "4. Bảng phân bổ ngân sách (giữ nguyên số liệu trên)\n"
        "5. Lưu ý cần chuẩn bị"
    )

    try:
        itinerary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {"itinerary": itinerary}
    except Exception as e:
        return {
            "itinerary": "Không thể tạo lịch trình tổng hợp lúc này.",
            "errors": [f"itinerary_agent LLM: {e}"],
        }