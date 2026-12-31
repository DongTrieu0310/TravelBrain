from app.schemas.travel import ChatRequest, TravelRequest, TravelResponse
from graph.workflow import run_travel_planner
from services.llm_service import generate_response
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Trip

from database.models import ChatMessage, Trip

router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Chào mừng bạn đến với TravelBrain",
        "status": "Đang hoạt động",
    }


@router.get("/health")
def health_check():
    return {
        "status": "Hoạt động tốt",
        "message": "Hệ thống trợ lý du lịch đã sẵn sàng",
    }


@router.get("/info")
def app_info():
    return {
        "name": "TravelBrain",
        "description": "Trợ lý AI lập kế hoạch du lịch",
        "language": "Tiếng Việt",
        "version": "1.0.0",
    }


@router.post("/trips/validate")
def validate_travel_request(request: TravelRequest):
    return {
        "message": "Thông tin chuyến đi hợp lệ",
        "travel_information": request.model_dump(),
    }


@router.post("/trips/plan", response_model=TravelResponse)
def plan_trip(request: TravelRequest,db: Session = Depends(get_db)):
    """Chạy toàn bộ workflow 6 Agent để lập kế hoạch du lịch."""
    try:
        result = run_travel_planner(
            departure=request.departure,
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            preferences=request.preferences,
            departure_iata=request.departure_iata,
            destination_iata=request.destination_iata,
        )
        trip = Trip(
            departure=request.departure,
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            preferences=request.preferences,
            budget_plan_json=json.dumps(result.get("budget_plan", {}), ensure_ascii=False),
            itinerary=result.get("itinerary", ""),
        )
        db.add(trip)
        db.commit()
        db.refresh(trip)
        return TravelResponse(
            trip_id=trip.id,
            message="Lập kế hoạch du lịch thành công",
            departure=request.departure,
            destination=request.destination,
            duration=request.duration,
            budget=request.budget,
            budget_plan=result.get("budget_plan", {}),
            destination_info=result.get("destination_info", {}),
            weather_info=result.get("weather_info", {}),
            flight_info=result.get("flight_info", {}),
            hotel_info=result.get("hotel_info", {}),
            activity_info=result.get("activity_info", {}),
            itinerary=result.get("itinerary", ""),
            itinerary_structured=result.get("itinerary_structured", {}),  # <-- thêm đúng dòng này
            errors=result.get("errors", []),
        )
    except Exception as e:
        print("PLAN TRIP ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Không thể lập kế hoạch du lịch. Vui lòng thử lại.",
        )


@router.post("/ai/chat")
def chat_with_ai(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        prompt = request.message
        if request.context:
            prompt = (
                f"Ngữ cảnh chuyến đi hiện tại:\n{request.context[:3000]}\n\n"
                f"Câu hỏi của người dùng:\n{request.message}"
            )

        answer = generate_response(prompt)

        # Nếu có trip_id thì lưu cả 2 tin nhắn vào bảng chat_messages
        if request.trip_id is not None:
            db.add(ChatMessage(trip_id=request.trip_id, role="user", content=request.message))
            db.add(ChatMessage(trip_id=request.trip_id, role="assistant", content=answer))
            db.commit()

        return {
            "message": "AI đã xử lý yêu cầu thành công",
            "trip_id": request.trip_id,
            "question": request.message,
            "answer": answer,
        }
    except Exception as e:
        print("GROQ ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Không thể kết nối đến dịch vụ AI. Vui lòng thử lại.",
        )

@router.get("/trips")
def list_trips(db: Session = Depends(get_db)):
    """Lấy danh sách các chuyến đi đã lưu (mới nhất lên đầu)."""
    trips = db.query(Trip).order_by(Trip.created_at.desc()).all()
    return [
        {
            "id": t.id,
            "departure": t.departure,
            "destination": t.destination,
            "duration": t.duration,
            "budget": t.budget,
            "preferences": t.preferences,
            "created_at": t.created_at.isoformat(),
        }
        for t in trips
    ]


@router.get("/trips/{trip_id}")
def get_trip(trip_id: int, db: Session = Depends(get_db)):
    """Xem chi tiết 1 chuyến đi đã lưu."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Không tìm thấy chuyến đi.")

    return {
        "id": trip.id,
        "departure": trip.departure,
        "destination": trip.destination,
        "duration": trip.duration,
        "budget": trip.budget,
        "preferences": trip.preferences,
        "budget_plan": json.loads(trip.budget_plan_json),
        "itinerary": trip.itinerary,
        "created_at": trip.created_at.isoformat(),
    }

@router.get("/trips/{trip_id}/messages")
def list_trip_messages(trip_id: int, db: Session = Depends(get_db)):
    """Lấy toàn bộ lịch sử chat của 1 chuyến đi (cũ đến mới)."""
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.trip_id == trip_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at.isoformat(),
        }
        for m in messages
    ]

@router.delete("/trips/{trip_id}")
def delete_trip(trip_id: int, db: Session = Depends(get_db)):
    """Xóa 1 chuyến đi đã lưu."""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Không tìm thấy chuyến đi.")

    db.delete(trip)
    db.commit()
    return {"message": f"Đã xóa chuyến đi #{trip_id}"}

