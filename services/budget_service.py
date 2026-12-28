def calculate_budget_plan(budget: float, duration: int) -> dict:
    """
    Phân bổ ngân sách chuyến đi (VND) theo từng hạng mục.
    - duration >= 2: có tính chi phí khách sạn theo số đêm (duration - 1).
    - duration == 1: đi về trong ngày nên không tính tiền khách sạn.
    """
    if budget <= 0:
        raise ValueError("Ngân sách phải lớn hơn 0")
    if duration <= 0:
        raise ValueError("Số ngày du lịch phải lớn hơn 0")

    nights = max(duration - 1, 0)

    if nights == 0:
        ratios = {
            "transport": 0.40,
            "hotel": 0.00,
            "food": 0.30,
            "activities": 0.20,
        }
    else:
        ratios = {
            "transport": 0.30,
            "hotel": 0.30,
            "food": 0.20,
            "activities": 0.10,
        }

    transport = round(budget * ratios["transport"])
    hotel = round(budget * ratios["hotel"])
    food = round(budget * ratios["food"])
    activities = round(budget * ratios["activities"])

    # Phần còn lại đưa vào quỹ dự phòng để tổng luôn khớp chính xác 100%
    reserve = round(budget) - (transport + hotel + food + activities)

    return {
        "total_budget": round(budget),
        "duration_days": duration,
        "nights": nights,
        "allocation": {
            "transport": transport,
            "hotel": hotel,
            "food": food,
            "activities": activities,
            "reserve": reserve,
        },
        "limits": {
            "hotel_per_night": round(hotel / nights) if nights > 0 else 0,
            "food_per_day": round(food / duration),
            "activities_per_day": round(activities / duration),
        },
    }


def evaluate_budget(total_budget: float, estimated_cost: float) -> dict:
    """Kiểm tra tổng chi phí ước tính có nằm trong ngân sách hay không."""
    difference = round(total_budget - estimated_cost)
    is_within_budget = difference >= 0

    if is_within_budget:
        message = f"Trong ngân sách (còn dư {difference:,} VND)"
    else:
        message = f"Vượt ngân sách {abs(difference):,} VND"

    return {
        "total_budget": round(total_budget),
        "estimated_cost": round(estimated_cost),
        "difference": difference,
        "is_within_budget": is_within_budget,
        "message": message,
    }