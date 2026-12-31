from graph.state import TravelState
from services.llm_service import generate_json_response

SYSTEM_PROMPT = (
    "Bạn là TravelBrain — chuyên gia lập lịch trình du lịch tổng thể. "
    "Luôn trả lời bằng tiếng Việt. "
    "Chỉ sử dụng thông tin được cung cấp; không tự bịa giá vé máy bay hay giá phòng chính xác."
)


def _format_markdown(data: dict, budget_plan: dict) -> str:
    """Chuyển JSON lịch trình thành Markdown đẹp để giữ tương thích với UI cũ."""
    lines = [f"## {data.get('title', 'Lịch trình du lịch')}"]
    if data.get("summary"):
        lines.append(data["summary"])

    for day in data.get("days", []):
        lines.append(f"\n### Ngày {day.get('day')}: {day.get('theme', '')}")
        for slot, label in [
            ("morning", "Sáng"),
            ("lunch", "Trưa"),
            ("afternoon", "Chiều"),
            ("evening", "Tối"),
        ]:
            if day.get(slot):
                lines.append(f"- **{label}:** {day[slot]}")

    alloc = budget_plan.get("allocation", {})
    if alloc:
        lines.append("\n### Phân bổ ngân sách cố định")
        lines.append(f"- Di chuyển: {alloc.get('transport', 0):,} VND")
        lines.append(f"- Khách sạn: {alloc.get('hotel', 0):,} VND")
        lines.append(f"- Ăn uống: {alloc.get('food', 0):,} VND")
        lines.append(f"- Tham quan: {alloc.get('activities', 0):,} VND")
        lines.append(f"- Dự phòng: {alloc.get('reserve', 0):,} VND")

    tips = data.get("tips", [])
    if tips:
        lines.append("\n### Lưu ý cần chuẩn bị")
        lines.extend(f"- {tip}" for tip in tips)

    return "\n".join(lines)


def itinerary_agent(state: TravelState) -> dict:
    """Tổng hợp kết quả của 5 agent trước thành cả JSON chuẩn và Markdown."""
    duration = state.get("duration", 1)
    budget_plan = state.get("budget_plan", {})

    prompt = (
        f"Hành trình: {state.get('departure')} -> {state.get('destination')} "
        f"({duration} ngày, {budget_plan.get('nights', 0)} đêm)\n"
        f"Tổng ngân sách: {budget_plan.get('total_budget', 0):,} VND\n"
        f"Sở thích: {state.get('preferences') or 'Không ghi rõ'}\n\n"
        f"Điểm đến: {state.get('destination_info', {}).get('summary', '')}\n"
        f"Thời tiết: {state.get('weather_info', {}).get('summary', '')}\n"
        f"Chuyến bay: {state.get('flight_info', {}).get('summary', '')}\n"
        f"Khách sạn: {state.get('hotel_info', {}).get('summary', '')}\n"
        f"Hoạt động: {state.get('activity_info', {}).get('summary', '')}\n\n"
        "Trả về JSON đúng cấu trúc sau:\n"
        "{\n"
        '  "title": "Tên lịch trình ngắn gọn",\n'
        '  "summary": "Tóm tắt chuyến đi & lưu ý thời tiết",\n'
        f'  "days": [  // đúng {duration} phần tử từ day=1 đến day={duration}\n'
        '    {"day": 1, "theme": "...", "morning": "...", "lunch": "...", "afternoon": "...", "evening": "..."}\n'
        "  ],\n"
        '  "tips": ["lưu ý 1", "lưu ý 2"]\n'
        "}"
    )

    try:
        structured = generate_json_response(prompt, system_prompt=SYSTEM_PROMPT)
        markdown = _format_markdown(structured, budget_plan)
        return {
            "itinerary_structured": structured,
            "itinerary": markdown,
        }
    except Exception as e:
        return {
            "itinerary_structured": {},
            "itinerary": "Không thể tạo lịch trình tổng hợp lúc này.",
            "errors": [f"itinerary_agent LLM: {e}"],
        }