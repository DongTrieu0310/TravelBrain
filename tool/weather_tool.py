import httpx

from config.settings import settings

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str) -> dict:
    """Lấy thông tin thời tiết hiện tại của một thành phố."""
    if not settings.OPENWEATHER_API_KEY:
        return {"error": "Chưa cấu hình OPENWEATHER_API_KEY trong file .env"}

    params = {
        "q": city,
        "appid": settings.OPENWEATHER_API_KEY,
        "units": "metric",
        "lang": "vi",
    }

    try:
        response = httpx.get(OPENWEATHER_URL, params=params, timeout=10.0)
        response.raise_for_status()
        data = response.json()

        return {
            "city": data.get("name", city),
            "temperature_c": data["main"]["temp"],
            "feels_like_c": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "description": data["weather"][0]["description"],
            "wind_speed_ms": data["wind"]["speed"],
        }
    except httpx.HTTPStatusError as e:
        return {"error": f"OpenWeather trả về lỗi {e.response.status_code} cho '{city}'"}
    except Exception as e:
        return {"error": f"Không lấy được thời tiết: {e}"}