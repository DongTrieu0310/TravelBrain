"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8000/api";

type DayPlan = {
  day: number;
  theme?: string;
  morning?: string;
  lunch?: string;
  afternoon?: string;
  evening?: string;
};

type TripData = {
  trip_id?: number;
  budget_plan?: { allocation?: Record<string, number> };
  itinerary?: string;
  itinerary_structured?: {
    title?: string;
    summary?: string;
    days?: DayPlan[];
    tips?: string[];
  };
};

type ChatItem = { role: "user" | "assistant"; content: string };

export default function Home() {
  const [departure, setDeparture] = useState("TP.HCM");
  const [destination, setDestination] = useState("Da Nang");
  const [duration, setDuration] = useState(3);
  const [budget, setBudget] = useState(5000000);
  const [preferences, setPreferences] = useState("biển, ẩm thực địa phương");

  const [trip, setTrip] = useState<TripData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [chat, setChat] = useState<ChatItem[]>([]);
  const [question, setQuestion] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  async function handlePlan(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE}/trips/plan`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          departure,
          destination,
          duration: Number(duration),
          budget: Number(budget),
          preferences,
        }),
      });
      if (!res.ok) throw new Error(`API lỗi ${res.status}`);
      const data = await res.json();
      setTrip(data);
      setChat([]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không gọi được Backend.");
    } finally {
      setLoading(false);
    }
  }

  async function handleChat(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    const userMsg = question.trim();
    setQuestion("");
    setChat((prev) => [...prev, { role: "user", content: userMsg }]);
    setChatLoading(true);
    try {
      const res = await fetch(`${API_BASE}/ai/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: userMsg,
          context: trip?.itinerary || null,
          trip_id: trip?.trip_id || null,
        }),
      });
      const data = await res.json();
      setChat((prev) => [
        ...prev,
        { role: "assistant", content: data.answer || "Không có phản hồi." },
      ]);
    } catch {
      setChat((prev) => [
        ...prev,
        { role: "assistant", content: "Không kết nối được tới AI." },
      ]);
    } finally {
      setChatLoading(false);
    }
  }

  const alloc = trip?.budget_plan?.allocation;
  const structured = trip?.itinerary_structured;

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900 p-6">
      <div className="max-w-7xl mx-auto">
        <header className="mb-6">
          <h1 className="text-3xl font-bold">TravelBrain</h1>
          <p className="text-slate-600">Trợ lý AI lập kế hoạch du lịch đa tác tử</p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Cột trái: Form + Chat */}
          <section className="lg:col-span-5 space-y-6">
            <form
              onSubmit={handlePlan}
              className="bg-white rounded-2xl shadow-sm border p-5 space-y-3"
            >
              <h2 className="font-semibold text-lg">1. Thông tin chuyến đi</h2>
              <input
                className="w-full border rounded-lg px-3 py-2"
                placeholder="Điểm xuất phát"
                value={departure}
                onChange={(e) => setDeparture(e.target.value)}
              />
              <input
                className="w-full border rounded-lg px-3 py-2"
                placeholder="Điểm đến"
                value={destination}
                onChange={(e) => setDestination(e.target.value)}
              />
              <div className="grid grid-cols-2 gap-3">
                <input
                  type="number"
                  min={1}
                  className="border rounded-lg px-3 py-2"
                  placeholder="Số ngày"
                  value={duration}
                  onChange={(e) => setDuration(Number(e.target.value))}
                />
                <input
                  type="number"
                  step={500000}
                  min={500000}
                  className="border rounded-lg px-3 py-2"
                  placeholder="Ngân sách (VND)"
                  value={budget}
                  onChange={(e) => setBudget(Number(e.target.value))}
                />
              </div>
              <input
                className="w-full border rounded-lg px-3 py-2"
                placeholder="Sở thích"
                value={preferences}
                onChange={(e) => setPreferences(e.target.value)}
              />
              <button
                type="submit"
                disabled={loading}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 rounded-lg disabled:opacity-50"
              >
                {loading ? "6 Agent đang lập lịch..." : "Tạo lịch trình bằng AI"}
              </button>
              {error && <p className="text-red-600 text-sm">{error}</p>}
            </form>

            <div className="bg-white rounded-2xl shadow-sm border p-5 space-y-3">
              <h2 className="font-semibold text-lg">2. Hỏi đáp theo ngữ cảnh</h2>
              <div className="max-h-72 overflow-y-auto space-y-2">
                {chat.map((m, idx) => (
                  <div
                    key={idx}
                    className={`p-3 rounded-xl text-sm whitespace-pre-wrap ${
                      m.role === "user"
                        ? "bg-blue-50 text-blue-900 ml-6"
                        : "bg-slate-100 text-slate-800 mr-6"
                    }`}
                  >
                    {m.content}
                  </div>
                ))}
              </div>
              <form onSubmit={handleChat} className="flex gap-2">
                <input
                  className="flex-1 border rounded-lg px-3 py-2 text-sm"
                  placeholder="Hỏi thêm về lịch trình..."
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                />
                <button
                  type="submit"
                  disabled={chatLoading}
                  className="bg-slate-900 text-white px-4 py-2 rounded-lg text-sm disabled:opacity-50"
                >
                  Gửi
                </button>
              </form>
            </div>
          </section>

          {/* Cột phải: Ngân sách + Lịch trình */}
          <section className="lg:col-span-7 space-y-4">
            {!trip ? (
              <div className="bg-white rounded-2xl border p-10 text-center text-slate-500">
                Nhập thông tin bên trái và bấm <b>Tạo lịch trình bằng AI</b> để bắt đầu.
              </div>
            ) : (
              <>
                {alloc && (
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
                    {[
                      ["Di chuyển", alloc.transport],
                      ["Khách sạn", alloc.hotel],
                      ["Ăn uống", alloc.food],
                      ["Tham quan", alloc.activities],
                      ["Dự phòng", alloc.reserve],
                    ].map(([label, val]) => (
                      <div key={String(label)} className="bg-white rounded-xl border p-3">
                        <p className="text-xs text-slate-500">{label}</p>
                        <p className="font-semibold text-sm">
                          {Number(val || 0).toLocaleString("vi-VN")} đ
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                {structured?.days?.length ? (
                  <div className="space-y-4">
                    <div className="bg-white rounded-2xl border p-5">
                      <h2 className="text-xl font-bold">{structured.title}</h2>
                      <p className="text-slate-600 mt-1">{structured.summary}</p>
                    </div>
                    {structured.days.map((d) => (
                      <div key={d.day} className="bg-white rounded-2xl border p-5 space-y-2">
                        <h3 className="font-semibold text-lg">
                          Ngày {d.day}: {d.theme}
                        </h3>
                        <p className="text-sm"><b>Sáng:</b> {d.morning}</p>
                        <p className="text-sm"><b>Trưa:</b> {d.lunch}</p>
                        <p className="text-sm"><b>Chiều:</b> {d.afternoon}</p>
                        <p className="text-sm"><b>Tối:</b> {d.evening}</p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="bg-white rounded-2xl border p-5 whitespace-pre-wrap text-sm">
                    {trip.itinerary}
                  </div>
                )}
              </>
            )}
          </section>
        </div>
      </div>
    </main>
  );
}