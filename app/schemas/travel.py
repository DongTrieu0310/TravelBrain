from pydantic import BaseModel,Field
from typing import Optional

class TravelRequest(BaseModel):
    departure : str = Field(...,description="Địa chỉ xuất phát")
    destination : str = Field(...,description= "Địa điểm muốn du lịch")
    duration : int = Field (...,gt=0,description="Số ngày du lịch")
    budget : float = Field (...,gt=0,description="Ngân sách dự kiến")
    preferences : Optional[str] = Field(default=None,description="Sở thích du lịch")

class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        description="Câu hỏi hoặc yêu cầu du lịch của người dùng"
    )