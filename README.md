# TravelBrain — Multi-Agent AI Travel Planner

Hệ thống AI hỗ trợ lập kế hoạch du lịch thông minh theo kiến trúc **Multi-Agent (LangGraph)**, kết hợp dữ liệu thực tế từ nhiều API và giao diện web tương tác (Streamlit & Next.js).

## Kiến trúc hệ thống

- **Backend:** FastAPI, Pydantic, SQLAlchemy (SQLite)
- **Multi-Agent Orchestration:** LangGraph (chạy song song 4 nhánh độc lập, tổng hợp bằng `itinerary_agent`)
- **LLM:** Groq API (`openai/gpt-oss-120b`)
- **External Tools:**
  - `weather_tool`: OpenWeather API (thời tiết thực tế)
  - `tavily_tool`: Tavily Search API (thông tin điểm đến, khách sạn, hoạt động)
  - `flight_tool`: AviationStack API (chuyến bay, có dữ liệu mô phỏng dự phòng)
- **Frontend:**
  - `frontend/app.py`: Streamlit (giao diện nhanh 2 cột)
  - `frontend-web/`: Next.js + Tailwind CSS (hiển thị thẻ lịch trình từ Structured JSON Output)
- **Deployment & Test:** Docker / Docker Compose, pytest

### Luồng xử lý 6 Agent
`START` → chạy song song [`destination`, `weather`, `flight`, `hotel`] → `activity` (dựa trên thời tiết) → `itinerary` (tổng hợp JSON + Markdown) → `END`

## Cài đặt & Cấu hình

```cmd
pip install -r requirements.txt
copy .env.example .env
```

Điền API keys của bạn vào file `.env`:
```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=sqlite:///./travelbrain.db
```

## Cách chạy ứng dụng

### 1. Chạy Backend (FastAPI)
```cmd
uvicorn app.main:app --reload
```
Swagger UI: `http://127.0.0.1:8000/docs`

### 2. Chạy Frontend
- **Bản Streamlit:**
  ```cmd
  streamlit run frontend/app.py
  ```
  Mở `http://localhost:8501`

- **Bản Next.js:**
  ```cmd
  cd frontend-web
  npm run dev
  ```
  Mở `http://localhost:3000`

### 3. Chạy bằng Docker (tùy chọn)
```cmd
docker compose up --build
```

## Các API chính

| Method | Endpoint | Mô tả |
|---|---|---|
| `GET` | `/api/health` | Kiểm tra trạng thái server |
| `POST` | `/api/trips/plan` | Chạy 6 Agent lập lịch trình & lưu vào SQLite |
| `POST` | `/api/ai/chat` | Hỏi đáp AI theo ngữ cảnh (lưu lịch sử theo `trip_id`) |
| `GET` | `/api/trips` | Danh sách các chuyến đi đã lưu |
| `GET` | `/api/trips/{trip_id}` | Chi tiết 1 chuyến đi |
| `GET` | `/api/trips/{trip_id}/messages` | Lịch sử chat của chuyến đi |
| `DELETE` | `/api/trips/{trip_id}` | Xóa chuyến đi |

## Chạy kiểm thử (Unit Test)

```cmd
pytest -v
```
pip install -r requirements.txt
copy .env.example .env

Điền API keys của bạn vào file .env:
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
DATABASE_URL=sqlite:///./travelbrain.db

1. Chạy Backend (FastAPI)
uvicorn app.main:app --reload
Swagger UI: http://127.0.0.1:8000/docs
2. Chạy Frontend
streamlit run frontend/app.py
Mở http://localhost:8501
3. Chạy bằng Docker (tùy chọn)
docker compose up --build

Các API Chính 
Method	Endpoint	                    Mô tả
GET	/api/health                         Kiểm tra trạng thái server
POST	/api/trips/plan	                Chạy 6 Agent lập lịch trình & lưu vào SQLite
POST	/api/ai/chat	                Hỏi đáp AI theo ngữ cảnh (lưu lịch sử theo trip_id)
GET	/api/trips	                        Danh sách các chuyến đi đã lưu
GET	/api/trips/{trip_id}	            Chi tiết 1 chuyến đi
GET	/api/trips/{trip_id}/messages	    Lịch sử chat của chuyến đi
DELETE	/api/trips/{trip_id}	        Xóa chuyến đi