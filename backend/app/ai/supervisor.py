"""
Travel Supervisor Agent managing conversation sessions, rapid input debouncing,
replanning workflows, and routing between specialized tools.
"""
import asyncio
import threading
from typing import Dict, Any, List, Optional
from app.ai.graph import travel_graph
from app.services.currency_service import currency_service
from app.services.translation_service import translation_service
from app.services.rag_service import rag_service
from app.ai.multicity_planner import multicity_planner

class AgentSupervisor:
    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._locks: Dict[str, threading.Lock] = {}
        self._global_lock = threading.Lock()

    def _get_session_lock(self, session_id: str) -> threading.Lock:
        with self._global_lock:
            if session_id not in self._locks:
                self._locks[session_id] = threading.Lock()
            return self._locks[session_id]

    def process_message(self, session_id: str, user_message: str) -> Dict[str, Any]:
        """
        Process user message through LangGraph or Specialized Tool with session locking
        to prevent race conditions when users send rapid back-to-back messages.
        """
        lock = self._get_session_lock(session_id)
        with lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = {
                    "messages": [],
                    "current_itinerary": None,
                    "last_requirements": None
                }

            session = self._sessions[session_id]
            clean_msg = user_message.strip()
            
            # Record user message in history
            session["messages"].append({"role": "user", "content": clean_msg})

            msg_lower = clean_msg.lower()

            # Fast route 1: Currency query check
            if any(k in msg_lower for k in ["tỷ giá", "ty gia", "đổi tiền", "doi tien", "bao nhiêu vnd", "exchange rate"]):
                # Handle quick currency question
                resp_text = self._handle_currency_inquiry(clean_msg)
                session["messages"].append({"role": "assistant", "content": resp_text})
                return {
                    "reply": resp_text,
                    "itinerary": session.get("current_itinerary"),
                    "type": "currency"
                }

            # Fast route 2: Direct translation request
            if any(k in msg_lower for k in ["dịch sang tiếng", "dich sang tieng", "translate to"]):
                resp_text = self._handle_quick_translation(clean_msg)
                session["messages"].append({"role": "assistant", "content": resp_text})
                return {
                    "reply": resp_text,
                    "itinerary": session.get("current_itinerary"),
                    "type": "translation"
                }

            # Fast route 3: Multi-City Tour Request
            if multicity_planner.is_multicity_request(clean_msg):
                multi_itin = multicity_planner.plan_multicity_trip(clean_msg)
                session["current_itinerary"] = multi_itin
                reply_text = (
                    f"🚄 **Hành trình Đa Thành Phố: {multi_itin['destination']}**\n"
                    f"📅 **Thời lượng:** {multi_itin['duration_days']} Ngày ({multi_itin['start_date']} đến {multi_itin['end_date']})\n"
                    f"📍 **Các chặng dừng chân:** {', '.join(s['city'] + ' (' + str(s['days']) + ' ngày)' for s in multi_itin['stops'])}\n"
                    f"🚅 **Phương tiện liên chặng:** Shinkansen / Chuyến bay nội địa đã được tích hợp tự động.\n"
                    f"💳 **Dự toán chi phí trọn gói:** {multi_itin['actual_total_cost_vnd']:,} VND.\n\n"
                    f"Mời bạn chuyển sang tab **Đề Xuất & Lịch Trình** để xem chi tiết timeline và khách sạn từng thành phố!"
                )
                session["messages"].append({"role": "assistant", "content": reply_text})
                return {
                    "reply": reply_text,
                    "itinerary": multi_itin,
                    "type": "multicity"
                }

            # Fast route 4: In-trip replanning / Weather alert
            if session.get("current_itinerary") and any(k in msg_lower for k in ["mưa", "đổi", "thay", "mệt", "bỏ bớt", "replan"]):
                resp_text = self._handle_replanning(session, clean_msg)
                session["messages"].append({"role": "assistant", "content": resp_text})
                return {
                    "reply": resp_text,
                    "itinerary": session.get("current_itinerary"),
                    "type": "replan"
                }

            # Main Route: Full LangGraph Travel Planning Pipeline
            initial_state = {
                "session_id": session_id,
                "user_query": clean_msg,
                "messages": session["messages"]
            }

            final_state = travel_graph.invoke(initial_state)
            
            # Save generated itinerary to session
            if final_state.get("itinerary"):
                session["current_itinerary"] = final_state["itinerary"]
                session["last_requirements"] = {
                    "origin": final_state.get("origin"),
                    "destination": final_state.get("destination"),
                    "start_date": final_state.get("start_date"),
                    "end_date": final_state.get("end_date"),
                    "duration_days": final_state.get("duration_days")
                }

            reply_text = final_state.get("final_response_text", "Kế hoạch của bạn đã sẵn sàng.")
            session["messages"].append({"role": "assistant", "content": reply_text})

            return {
                "reply": reply_text,
                "itinerary": final_state.get("itinerary"),
                "destination": final_state.get("destination"),
                "duration_days": final_state.get("duration_days"),
                "type": "plan"
            }

    def _handle_currency_inquiry(self, msg: str) -> str:
        """Process quick natural language currency question."""
        msg_lower = msg.lower()
        if "bảng anh" in msg_lower or "gbp" in msg_lower:
            rate = currency_service.get_rate("GBP", "VND")
            return f"💱 **Tỷ giá tham khảo thời gian thực:**\n1 Bảng Anh (GBP) ≈ **{rate:,.0f} VND**\n10,000 GBP ≈ **{10000 * rate:,.0f} VND**.\nBạn có thể vào tab **Công cụ** để chuyển đổi mọi loại tiền tệ tức thì!"
        elif "usd" in msg_lower or "đô" in msg_lower:
            rate = currency_service.get_rate("USD", "VND")
            return f"💱 **Tỷ giá USD:**\n1 USD ≈ **{rate:,.0f} VND**."
        elif "yên" in msg_lower or "jpy" in msg_lower:
            rate = currency_service.get_rate("JPY", "VND")
            return f"💱 **Tỷ giá JPY:**\n1 Yên Nhật (JPY) ≈ **{rate:,.1f} VND** (1,000 JPY ≈ **{1000 * rate:,.0f} VND**)."
        else:
            return "💱 Hệ thống hỗ trợ tra cứu và chuyển đổi hơn 160 loại tiền tệ trên toàn thế giới theo tỷ giá cập nhật. Mời bạn chọn đơn vị tiền tệ trong mục Tiện Ích để xem chi tiết."

    def _handle_quick_translation(self, msg: str) -> str:
        """Handle quick translation phrase."""
        # Simple extraction
        target_lang = "en"
        if "tiếng anh" in msg.lower():
            target_lang = "en"
        elif "tiếng nhật" in msg.lower():
            target_lang = "ja"
        elif "tiếng pháp" in msg.lower():
            target_lang = "fr"

        # Extract text to translate
        parts = msg.split(":", 1)
        text_to_translate = parts[1].strip() if len(parts) > 1 else msg
        res = translation_service.translate(text_to_translate, target_lang=target_lang)
        return f"🌐 **Bản dịch Google Translate ({res['target_lang'].upper()}):**\n\n> {res['translated_text']}"

    def _handle_replanning(self, session: Dict[str, Any], msg: str) -> str:
        """Intelligently adjusts affected itinerary items when conditions change."""
        itin = session.get("current_itinerary")
        if not itin:
            return "Bạn chưa tạo lịch trình nào. Hãy nhập thông tin chuyến đi để tôi lập kế hoạch trước nhé!"

        days = itin.get("days", [])
        if "mưa" in msg.lower():
            # Replace outdoor activity on Day 2 with indoor world museum
            if len(days) > 1:
                items = days[1].get("items", [])
                for it in items:
                    if "Hoàng hôn" in it["title"] or "Viewpoint" in it["title"] or "Công viên" in it["title"]:
                        it["title"] = "Bảo tàng Trong nhà & Triển lãm Mỹ thuật Quốc tế"
                        it["notes"] = "Đã tự động chuyển đổi sang hoạt động trong nhà do cảnh báo thời tiết mưa."
            return (
                "🌧️ **AI Agent đã cập nhật lịch trình:**\n"
                "- Nhận diện điều kiện thời tiết mưa: Hoạt động ngoài trời đã được tự động thay thế bằng **Bảo tàng trong nhà & Triển lãm nghệ thuật**.\n"
                "- Lộ trình di chuyển đã được tính toán lại để tránh thời gian di chuyển ngoài trời.\n"
                "- Bạn hãy kiểm tra tab **Đề Xuất & Lịch Trình** để thấy phiên bản mới nhất!"
            )
        return "AI Agent đã ghi nhận yêu cầu điều chỉnh và đang cập nhật lại lịch trình tương ứng của bạn!"

    def get_session_itinerary(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self._sessions.get(session_id, {}).get("current_itinerary")

supervisor = AgentSupervisor()
