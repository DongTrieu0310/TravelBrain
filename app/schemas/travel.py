from typing import Optional
from pydantic import BaseModel, Field


class TravelRequest(BaseModel):
    departure: str = Field(..., description="Địa điểm xuất phát")
    destination: str = Field(..., description="Địa điểm muốn du lịch")
    duration: int = Field(..., gt=0, description="Số ngày du lịch")
    budget: float = Field(..., gt=0, description="Ngân sách dự kiến (VND)")
    preferences: Optional[str] = Field(default=None, description="Sở thích du lịch")
    departure_iata: str = Field(default="", description="Mã sân bay đi (vd: SGN), tùy chọn")
    destination_iata: str = Field(default="", description="Mã sân bay đến (vd: DAD), tùy chọn")


class TravelResponse(BaseModel):
    message: str
    departure: str
    destination: str
    duration: int
    budget: float
    budget_plan: dict
    destination_info: dict
    weather_info: dict
    flight_info: dict
    hotel_info: dict
    activity_info: dict
    itinerary: str
    errors: list[str] = []


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="Câu hỏi hoặc yêu cầu du lịch của người dùng",
    )
    context: Optional[str] = Field(
        default=None,
        description="Ngữ cảnh chuyến đi (vd: lịch trình vừa lập) để AI trả lời sát hơn",
    )

class TravelResponse(BaseModel):
    trip_id: Optional[int] = None
    message: str
    # ... giữ nguyên các trường cũ ...


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="Câu hỏi hoặc yêu cầu du lịch của người dùng",
    )
    context: Optional[str] = Field(
        default=None,
        description="Ngữ cảnh chuyến đi (vd: lịch trình vừa lập) để AI trả lời sát hơn",
    )
    trip_id: Optional[int] = Field(
        default=None,
        description="ID chuyến đi để lưu lịch sử chat vào Database",
    )