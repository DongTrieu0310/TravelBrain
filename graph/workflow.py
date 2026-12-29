from typing import Optional

from langgraph.graph import END, START, StateGraph

from app.agents.activity_agent import activity_agent
from app.agents.destination_agent import destination_agent
from app.agents.flight_agent import flight_agent
from app.agents.hotel_agent import hotel_agent
from app.agents.itinerary_agent import itinerary_agent
from app.agents.weather_agent import weather_agent
from graph.state import TravelState, create_initial_state


def build_travel_graph():
    """Tạo và compile đồ thị điều phối 6 agent của TravelBrain."""
    workflow = StateGraph(TravelState)

    # 1. Đăng ký 6 node (mỗi node là 1 hàm agent)
    workflow.add_node("destination", destination_agent)
    workflow.add_node("weather", weather_agent)
    workflow.add_node("flight", flight_agent)
    workflow.add_node("hotel", hotel_agent)
    workflow.add_node("activity", activity_agent)
    workflow.add_node("itinerary", itinerary_agent)

    # 2. Fan-out: 4 agent độc lập chạy song song từ START
    workflow.add_edge(START, "destination")
    workflow.add_edge(START, "weather")
    workflow.add_edge(START, "flight")
    workflow.add_edge(START, "hotel")

    # 3. activity chờ weather xong để biết tình hình thời tiết
    workflow.add_edge("weather", "activity")

    # 4. Fan-in: itinerary chờ cả 4 nhánh xong rồi mới tổng hợp
    workflow.add_edge("destination", "itinerary")
    workflow.add_edge("flight", "itinerary")
    workflow.add_edge("hotel", "itinerary")
    workflow.add_edge("activity", "itinerary")

    # 5. Kết thúc luồng
    workflow.add_edge("itinerary", END)

    return workflow.compile()


# Compile 1 lần duy nhất để tái sử dụng cho mọi request API
travel_graph = build_travel_graph()


def run_travel_planner(
    departure: str,
    destination: str,
    duration: int,
    budget: float,
    preferences: Optional[str] = None,
    departure_iata: str = "",
    destination_iata: str = "",
) -> TravelState:
    """Hàm gọn để chạy toàn bộ workflow lập kế hoạch du lịch."""
    initial_state = create_initial_state(
        departure=departure,
        destination=destination,
        duration=duration,
        budget=budget,
        preferences=preferences,
        departure_iata=departure_iata,
        destination_iata=destination_iata,
    )
    return travel_graph.invoke(initial_state)