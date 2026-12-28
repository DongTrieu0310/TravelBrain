from tavily import TavilyClient

from config.settings import settings


def search_web(query: str, max_results: int = 5) -> dict:
    """Tìm kiếm thông tin du lịch trên web bằng Tavily."""
    if not settings.TAVILY_API_KEY:
        return {"error": "Chưa cấu hình TAVILY_API_KEY trong file .env", "results": []}

    try:
        client = TavilyClient(api_key=settings.TAVILY_API_KEY)
        response = client.search(query=query, max_results=max_results)

        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
            }
            for item in response.get("results", [])
        ]

        return {"query": query, "results": results}
    except Exception as e:
        return {"error": f"Không tìm kiếm được Tavily: {e}", "results": []}