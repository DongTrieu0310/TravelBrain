import operator
from typing import Annotated, Optional, TypedDict

from services.budget_service import calculate_budget_plan


class TravelState(TypedDict, total=False):
    # --- 1. Dữ liệu đầu vào từ người dùng ---
    departure: str
    destination: str
    duration: int
    budget: float
    preferences: Optional[str]
    departure_iata: str      # Mã sân bay đi (vd: SGN), tùy chọn
    destination_iata: str    # Mã sân bay đến (vd: DAD), tùy chọn

    # --- 2. Dữ liệu tính toán bằng code thường (Chặng 3) ---
    budget_plan: dict

    # --- 3. Kết quả do từng Agent ghi vào ---
    destination_info: dict   # destination_agent
    weather_info: dict       # weather_agent
    flight_info: dict        # flight_agent
    hotel_info: dict         # hotel_agent
    activity_info: dict      # activity_agent

    # --- 4. Kết quả tổng hợp cuối cùng ---
    itinerary: str           # itinerary_agent
    itinerary_structured: dict

    # --- 5. Ghi nhận lỗi nếu có agent gặp sự cố ---
    errors: Annotated[list[str], operator.add]



def create_initial_state(
    departure: str,
    destination: str,
    duration: int,
    budget: float,
    preferences: Optional[str] = None,
    departure_iata: str = "",
    destination_iata: str = "",
) -> TravelState:
    """Tạo state ban đầu để đưa vào LangGraph workflow."""
    return {
        "departure": departure,
        "destination": destination,
        "duration": duration,
        "budget": budget,
        "preferences": preferences,
        "departure_iata": departure_iata,
        "destination_iata": destination_iata,
        "budget_plan": calculate_budget_plan(budget, duration),
        "destination_info": {},
        "weather_info": {},
        "flight_info": {},
        "hotel_info": {},
        "activity_info": {},
        "itinerary": "",
        "itinerary_structured": {},
        "errors": [],
    }