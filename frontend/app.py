import os
import httpx
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000/api")

st.set_page_config(page_title="TravelBrain - Trợ lý du lịch AI", layout="wide")
st.title("TravelBrain — Trợ lý du lịch AI")

# Lưu trạng thái trên giao diện
if "current_trip" not in st.session_state:
    st.session_state.current_trip = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- Sidebar: Lịch sử chuyến đi từ Database ---
with st.sidebar:
    st.header("Lịch sử chuyến đi")
    if st.button("Tải lại danh sách"):
        st.rerun()

    try:
        resp = httpx.get(f"{API_BASE}/trips", timeout=5.0)
        trips = resp.json() if resp.status_code == 200 else []
    except Exception:
        trips = []
        st.caption("Chưa kết nối được Backend FastAPI.")

    for t in trips:
        col_a, col_b = st.columns([4, 1])
        with col_a:
            if st.button(
                f"{t['departure']} → {t['destination']} ({t['duration']}N)",
                key=f"load_{t['id']}",
            ):
                detail = httpx.get(f"{API_BASE}/trips/{t['id']}", timeout=5.0).json()
                st.session_state.current_trip = detail
                st.session_state.chat_history = []
                st.rerun()
        with col_b:
            if st.button("X", key=f"del_{t['id']}"):
                httpx.delete(f"{API_BASE}/trips/{t['id']}", timeout=5.0)
                st.rerun()

# --- Bố cục 2 cột chính ---
left_col, right_col = st.columns([1, 1.3])

with left_col:
    st.subheader("1. Lập kế hoạch chuyến đi")
    with st.form("trip_form"):
        departure = st.text_input("Điểm xuất phát", value="TP.HCM")
        destination = st.text_input("Điểm đến", value="Da Nang")
        duration = st.number_input("Số ngày", min_value=1, max_value=30, value=3)
        budget = st.number_input(
            "Ngân sách (VND)", min_value=500000, step=500000, value=5000000
        )
        preferences = st.text_input("Sở thích", value="biển, ẩm thực địa phương")
        submitted = st.form_submit_button("Tạo lịch trình bằng AI")

    if submitted:
        with st.spinner("6 Agent đang phối hợp lập lịch trình..."):
            try:
                res = httpx.post(
                    f"{API_BASE}/trips/plan",
                    json={
                        "departure": departure,
                        "destination": destination,
                        "duration": int(duration),
                        "budget": float(budget),
                        "preferences": preferences,
                    },
                    timeout=90.0,
                )
                if res.status_code == 200:
                    st.session_state.current_trip = res.json()
                    st.session_state.chat_history = []
                    st.success("Lập kế hoạch thành công!")
                else:
                    st.error(f"Lỗi API: {res.status_code} - {res.text}")
            except Exception as e:
                st.error(f"Không gọi được Backend: {e}")

    st.divider()
    st.subheader("2. Hỏi đáp thêm theo ngữ cảnh")
    for role, text in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(text)

    question = st.chat_input("Hỏi thêm về lịch trình vừa tạo...")
    if question:
        st.session_state.chat_history.append(("user", question))
        context = (
            st.session_state.current_trip.get("itinerary", "")
            if st.session_state.current_trip
            else None
        )
        try:
            res = httpx.post(
                f"{API_BASE}/ai/chat",
                json={"message": question, "context": context},
                timeout=30.0,
            )
            answer = (
                res.json().get("answer", "Không có phản hồi.")
                if res.status_code == 200
                else f"Lỗi API: {res.status_code}"
            )
        except Exception as e:
            answer = f"Không kết nối được AI: {e}"

        st.session_state.chat_history.append(("assistant", answer))
        st.rerun()

with right_col:
    st.subheader("Lịch trình & Ngân sách")
    trip = st.session_state.current_trip
    if not trip:
        st.info("Điền thông tin bên trái và bấm 'Tạo lịch trình bằng AI' để bắt đầu.")
    else:
        alloc = trip.get("budget_plan", {}).get("allocation", {})
        if alloc:
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Di chuyển", f"{alloc.get('transport', 0):,}")
            c2.metric("Khách sạn", f"{alloc.get('hotel', 0):,}")
            c3.metric("Ăn uống", f"{alloc.get('food', 0):,}")
            c4.metric("Tham quan", f"{alloc.get('activities', 0):,}")
            c5.metric("Dự phòng", f"{alloc.get('reserve', 0):,}")
            st.divider()

        st.markdown(trip.get("itinerary", ""))