from graph.state import TravelState
from services.llm_service import generate_response
from tool.flight_tool import search_flights

SYSTEM_PROMPT = (
    "Bạn là chuyên viên tư vấn di chuyển và chuyến bay. "
    "Luôn trả lời bằng tiếng Việt, ngắn gọn. "
    "TUYỆT ĐỐI không tự bịa giá vé hoặc mã chuyến bay không có trong dữ liệu."
)

# Bảng đổi nhanh tên thành phố phổ biến sang mã sân bay IATA
CITY_TO_IATA = {
    "ha noi": "HAN",
    "hanoi": "HAN",
    "tp.hcm": "SGN",
    "tphcm": "SGN",
    "ho chi minh": "SGN",
    "sai gon": "SGN",
    "da nang": "DAD",
    "nha trang": "CXR",
    "phu quoc": "PQC",
    "hue": "HUI",
    "da lat": "DLI",
    "can tho": "VCA",
    "hai phong": "HPH",
    "vinh": "VII",
}


def _resolve_iata(explicit_code: str, city_name: str) -> str:
    """Ưu tiên mã IATA truyền vào; nếu trống thì đoán từ tên thành phố."""
    if explicit_code:
        return explicit_code.strip().upper()
    key = city_name.strip().lower()
    for name, code in CITY_TO_IATA.items():
        if name in key:
            return code
    return ""


def flight_agent(state: TravelState) -> dict:
    """Tra cứu chuyến bay và gợi ý phương án phù hợp ngân sách di chuyển."""
    departure = state.get("departure", "")
    destination = state.get("destination", "")
    dep_iata = _resolve_iata(state.get("departure_iata", ""), departure)
    arr_iata = _resolve_iata(state.get("destination_iata", ""), destination)

    transport_budget = (
        state.get("budget_plan", {}).get("allocation", {}).get("transport", 0)
    )

    if not dep_iata or not arr_iata:
        return {
            "flight_info": {
                "raw": {},
                "summary": (
                    f"Chưa xác định được mã sân bay cho '{departure}' -> '{destination}'. "
                    "Hãy cung cấp departure_iata / destination_iata (vd: SGN, HAN, DAD)."
                ),
            }
        }

    raw_flights = search_flights(dep_iata, arr_iata, limit=5)

    prompt = (
        f"Hành trình: {departure} ({dep_iata}) -> {destination} ({arr_iata})\n"
        f"Ngân sách dành cho di chuyển (khứ hồi/ước tính): {transport_budget:,} VND\n"
        f"Dữ liệu chuyến bay: {raw_flights}\n\n"
        "Hãy tóm tắt các lựa chọn chuyến bay có sẵn, nêu rõ nếu đây là dữ liệu mô phỏng (source='mock'), "
        "và gợi ý cách tối ưu chi phí di chuyển phù hợp ngân sách. Không tự bịa giá vé cụ thể."
    )

    try:
        summary = generate_response(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "flight_info": {
                "raw": raw_flights,
                "summary": summary,
            }
        }
    except Exception as e:
        return {
            "flight_info": {"raw": raw_flights, "summary": "Lỗi khi tóm tắt chuyến bay bằng AI."},
            "errors": [f"flight_agent LLM: {e}"],
        }