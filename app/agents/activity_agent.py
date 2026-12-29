from graph.state import TravelState
from services.llm_service import generate_response
from tool.tavily_tool import search_web

SYSTEM_PROMPT = (
    "Bạn là chuyên gia gợi ý hoạt động du lịch, điểm tham quan và ẩm thực. "
    "Luôn trả lời bằng tiếng Việt, hấp dẫn, thực tế. "
    "Ưu tiên an toàn và phù hợp điều kiện thời tiết."
)


def activity_agent(state: TravelState) -> dict:
    """Tìm địa điểm vui chơi & ăn uống dựa trên sở thích, ngân sách và thời tiết."""
    destination = state.get("destination", "")
    preferences = state.get("preferences") or "tham quan, ẩm thực địa phương"
    weather_summary = state.get("weather_info", {}).get("summary", "Chưa có thông tin thời tiết.")
    limits = state.get("budget_plan", {}).get("limits", {})

    query = f"dia diem vui choi an uong {destination} {preferences}"
    raw_search = search_web(query, max_results=5)

    if raw_search.get("error"):
        return {
            "activity_info": {"sources": [], "summary": "Chưa tìm được hoạt động phù hợp."},
            "errors": [f"activity_agent: {raw_search['error']}"],
        }

    results = raw_search.get("results", [])
    context = "\n\n".join(
        f"- {r['title']} ({r['url']}): {r['content'][:400]}"
        for r in results
    )

    prompt = (
        f"Điểm đến: {destination}\n"
        f"Số ngày: {state.get('duration', 1)} ngày\n"
        f"Sở thích: {preferences}\n"
        f"Ngân sách tham quan/ngày: {limits.get('activities_per_day', 0):,} VND\n"
        f"Ngân sách ăn uống/ngày: {limits.get('food_per_day', 0):,} VND\n"
        f"Tóm tắt thời tiết:\n{weather_summary}\n\n"
        f"Thông tin tìm được:\n{context}\n\n"
        "Hãy đề xuất danh sách điểm tham quan và quán/món ăn nên thử phù hợp thời tiết "
        "(nếu có mưa thì ưu tiên hoạt động trong nhà), chia rõ nhóm ngoài trời / trong nhà / ẩm thực."
    )

    try:
        summary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "activity_info": {
                "sources": [{"title": r["title"], "url": r["url"]} for r in results],
                "summary": summary,
            }
        }
    except Exception as e:
        return {
            "activity_info": {"sources": [], "summary": "Lỗi khi tổng hợp hoạt động bằng AI."},
            "errors": [f"activity_agent LLM: {e}"],
        }