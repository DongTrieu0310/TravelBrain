from graph.state import TravelState
from services.llm_service import generate_response
from tool.tavily_tool import search_web

SYSTEM_PROMPT = (
    "Bạn là chuyên gia thông tin điểm đến du lịch. "
    "Luôn trả lời bằng tiếng Việt, rõ ràng, súc tích. "
    "Chỉ tổng hợp từ kết quả tìm kiếm được cung cấp."
)


def destination_agent(state: TravelState) -> dict:
    """Tìm hiểu thông tin tổng quan, văn hóa và mẹo di chuyển tại điểm đến."""
    destination = state.get("destination", "")
    query = f"kinh nghiem du lich {destination} di chuyen an uong luu y"
    raw_search = search_web(query, max_results=4)

    if raw_search.get("error"):
        return {
            "destination_info": {"sources": [], "summary": "Chưa tìm được thông tin điểm đến."},
            "errors": [f"destination_agent: {raw_search['error']}"],
        }

    results = raw_search.get("results", [])
    context = "\n\n".join(
        f"- {r['title']} ({r['url']}): {r['content'][:400]}"
        for r in results
    )

    prompt = (
        f"Điểm đến: {destination}\n"
        f"Sở thích người dùng: {state.get('preferences') or 'Không ghi rõ'}\n\n"
        f"Thông tin tìm được:\n{context}\n\n"
        "Hãy tóm tắt ngắn gọn (4-6 gạch đầu dòng): điểm nổi bật, cách đi lại nội thành, "
        "ẩm thực nên thử và mẹo cần lưu ý."
    )

    try:
        summary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "destination_info": {
                "sources": [{"title": r["title"], "url": r["url"]} for r in results],
                "summary": summary,
            }
        }
    except Exception as e:
        return {
            "destination_info": {"sources": [], "summary": "Lỗi khi tổng hợp điểm đến bằng AI."},
            "errors": [f"destination_agent LLM: {e}"],
        }