from fastapi import APIRouter, HTTPException

from app.schemas.travel import TravelRequest, ChatRequest
from services.llm_service import generate_response
router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Chào mừng bạn đến với TravelBrain",
        "status": "Đang hoạt động"
    }
@router.get("/health")
def health_check():
    return {
        "status": "Hoạt động tốt",
        "message": "Hệ thống trợ lý du lịch đã sẵn sàng"
    }
@router.get("/info")
def app_info():
    return {
        "name" : "TravelBrain",
        "description" : "Trợ lý AI lập kế hoạch du lịch",
        "Language": "Tiếng Việt",
        "version": "1.0.0"
    }

@router.post("/trips/validate")
def validate_travel_request(request: TravelRequest):
    return {
        "message":"Thông tin chuyến đi hợp lệ",
        "travel_information" : request.model_dump()
    }
@router.post("/ai/chat")
def chat_with_ai(request: ChatRequest):
    try:
        answer = generate_response(request.message)

        return {
            "message": "AI đã xử lý yêu cầu thành công",
            "question": request.message,
            "answer": answer
        }

    except Exception as e:
        print("GROQ ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Không thể kết nối đến dịch vụ AI. Vui lòng thử lại."
        )