import httpx

from config.settings import settings

# Gói Free của AviationStack chỉ hỗ trợ http (không phải https)
AVIATIONSTACK_URL = "http://api.aviationstack.com/v1/flights"


def _mock_flights(dep_iata: str, arr_iata: str) -> dict:
    """Dữ liệu mẫu dự phòng khi chưa có key hoặc API Free bị giới hạn."""
    return {
        "source": "mock",
        "note": "Dữ liệu mô phỏng (chưa kết nối giá vé thời gian thực)",
        "flights": [
            {
                "airline": "Vietnam Airlines",
                "flight_number": "VN120",
                "departure_airport": dep_iata,
                "arrival_airport": arr_iata,
                "departure_time": "08:00",
                "arrival_time": "09:20",
                "status": "scheduled",
            },
            {
                "airline": "VietJet Air",
                "flight_number": "VJ132",
                "departure_airport": dep_iata,
                "arrival_airport": arr_iata,
                "departure_time": "14:15",
                "arrival_time": "15:35",
                "status": "scheduled",
            },
        ],
    }


def search_flights(dep_iata: str, arr_iata: str, limit: int = 5) -> dict:
    """
    Tra cứu chuyến bay theo mã sân bay IATA.
    Ví dụ: SGN (TP.HCM), HAN (Hà Nội), DAD (Đà Nẵng).
    """
    dep = dep_iata.strip().upper()
    arr = arr_iata.strip().upper()

    if not settings.AVIATIONSTACK_API_KEY:
        return _mock_flights(dep, arr)

    params = {
        "access_key": settings.AVIATIONSTACK_API_KEY,
        "dep_iata": dep,
        "arr_iata": arr,
        "limit": limit,
    }

    try:
        response = httpx.get(AVIATIONSTACK_URL, params=params, timeout=10.0)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            return {**_mock_flights(dep, arr), "api_warning": data["error"].get("message")}

        flights = [
            {
                "airline": item.get("airline", {}).get("name"),
                "flight_number": item.get("flight", {}).get("iata"),
                "departure_airport": item.get("departure", {}).get("iata"),
                "arrival_airport": item.get("arrival", {}).get("iata"),
                "departure_time": item.get("departure", {}).get("scheduled"),
                "arrival_time": item.get("arrival", {}).get("scheduled"),
                "status": item.get("flight_status"),
            }
            for item in data.get("data", [])
        ]

        if not flights:
            return _mock_flights(dep, arr)

        return {"source": "aviationstack", "flights": flights}
    except Exception as e:
        return {**_mock_flights(dep, arr), "api_warning": str(e)}