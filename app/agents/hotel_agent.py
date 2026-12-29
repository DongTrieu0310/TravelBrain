from graph.state import TravelState
from services.llm_service import generate_response
from tool.tavily_tool import search_web

SYSTEM_PROMPT = (
    "Bạn là chuyên gia tư vấn nơi lưu trú và khách sạn. "
    "Luôn trả lời bằng tiếng Việt, ngắn gọn và thực tế. "
    "Chỉ gợi ý từ kết quả tìm kiếm được cung cấp, không tự bịa giá phòng chính xác."
)


def hotel_agent(state: TravelState) -> dict:
    """Tìm gợi ý khách sạn phù hợp số đêm và hạn mức ngân sách mỗi đêm."""
    destination = state.get("destination", "")
    budget_plan = state.get("budget_plan", {})
    nights = budget_plan.get("nights", max(state.get("duration", 1) - 1, 0))
    hotel_per_night = budget_plan.get("limits", {}).get("hotel_per_night", 0)

    # Đi 1 ngày về trong ngày -> không cần tìm khách sạn
    if nights == 0:
        return {
            "hotel_info": {
                "sources": [],
                "summary": "Chuyến đi về trong ngày (0 đêm) nên không cần đặt khách sạn.",
            }
        }

    query = f"khach san tot gia khoang {hotel_per_night} VND {destination}"
    raw_search = search_web(query, max_results=4)

    if raw_search.get("error"):
        return {
            "hotel_info": {"sources": [], "summary": "Chưa tìm được thông tin khách sạn."},
            "errors": [f"hotel_agent: {raw_search['error']}"],
        }

    results = raw_search.get("results", [])
    context = "\n\n".join(
        f"- {r['title']} ({r['url']}): {r['content'][:400]}"
        for r in results
    )

    prompt = (
        f"Điểm đến: {destination}\n"
        f"Số đêm: {nights} đêm\n"
        f"Hạn mức mỗi đêm: {hotel_per_night:,} VND\n"
        f"Sở thích: {state.get('preferences') or 'Không ghi rõ'}\n\n"
        f"Kết quả tìm kiếm:\n{context}\n\n"
        "Hãy gợi ý 3 khách sạn hoặc khu vực nên ở phù hợp ngân sách (kèm lý do ngắn gọn). "
        "Không tự bịa giá chính xác nếu nguồn không ghi rõ."
    )

    try:
        summary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "hotel_info": {
                "sources": [{"title": r["title"], "url": r["url"]} for r in results],
                "summary": summary,
            }
        }
    except Exception as e:
        return {
            "hotel_info": {"sources": [], "summary": "Lỗi khi tổng hợp khách sạn bằng AI."},
            "errors": [f"hotel_agent LLM: {e}"],
        }