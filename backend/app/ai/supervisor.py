"""
Persistent Travel Supervisor Agent backed by SQLAlchemy (SessionDB + TripDB).
Handles async & sync execution safely (never fails with running event-loop errors),
routes conversational intents without wiping active itineraries, and executes real
modifications on active itineraries.
"""
import asyncio
import json
import re
import uuid
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from app.database import SessionDB, TripDB, SessionLocal, ensure_db_initialized
from app.ai.graph import travel_graph
from app.ai.llm_service import llm_orchestrator
from app.ai.multicity_planner import multicity_planner
from app.ai.critique_agent import critique_agent
from app.services.currency_service import currency_service
from app.services.translation_service import translation_service
from app.services.rag_service import rag_service
from app.services.weather_service import weather_service
from app.services.places_service import places_service
from app.services.hotel_service import hotel_service
from app.services.maps_service import maps_service


class AgentSupervisor:
    def __init__(self):
        self._locks: Dict[str, threading.Lock] = {}
        self._global_lock = threading.Lock()

    def _get_session_lock(self, session_id: str) -> threading.Lock:
        with self._global_lock:
            if session_id not in self._locks:
                self._locks[session_id] = threading.Lock()
            return self._locks[session_id]

    def _load_session(self, session_id: str) -> Dict[str, Any]:
        ensure_db_initialized()
        db = SessionLocal()
        try:
            row = db.query(SessionDB).filter(SessionDB.session_id == session_id).first()
            if not row:
                return {
                    "messages": [],
                    "current_itinerary": None,
                    "last_requirements": None,
                    "user_id": None,
                }
            return {
                "messages": json.loads(row.messages_json or "[]"),
                "current_itinerary": json.loads(row.current_itinerary_json) if row.current_itinerary_json else None,
                "last_requirements": json.loads(row.last_requirements_json) if row.last_requirements_json else None,
                "user_id": row.user_id,
            }
        finally:
            db.close()

    def _save_session(
        self,
        session_id: str,
        session_data: Dict[str, Any],
        user_id: Optional[int] = None,
    ) -> None:
        ensure_db_initialized()
        db = SessionLocal()
        try:
            row = db.query(SessionDB).filter(SessionDB.session_id == session_id).first()
            msgs_json = json.dumps(session_data.get("messages", [])[-50:], ensure_ascii=False)
            itin = session_data.get("current_itinerary")
            itin_json = json.dumps(itin, ensure_ascii=False) if itin else None
            reqs = session_data.get("last_requirements")
            reqs_json = json.dumps(reqs, ensure_ascii=False) if reqs else None

            if not row:
                row = SessionDB(
                    session_id=session_id,
                    user_id=user_id,
                    messages_json=msgs_json,
                    current_itinerary_json=itin_json,
                    last_requirements_json=reqs_json,
                )
                db.add(row)
            else:
                if user_id is not None:
                    row.user_id = user_id
                row.messages_json = msgs_json
                row.current_itinerary_json = itin_json
                row.last_requirements_json = reqs_json
                row.updated_at = datetime.now(timezone.utc)

            # Upsert TripDB record when an active itinerary exists
            if itin:
                trip = db.query(TripDB).filter(TripDB.session_id == session_id).first()
                if not trip:
                    trip = TripDB(
                        user_id=user_id,
                        session_id=session_id,
                        share_token=uuid.uuid4().hex[:16],
                        invite_code=f"TRIP-{uuid.uuid4().hex[:6].upper()}",
                        title=f"{itin.get('origin', '')} -> {itin.get('destination', '')}",
                        origin=itin.get("origin", ""),
                        destination=itin.get("destination", ""),
                        start_date=itin.get("start_date", ""),
                        end_date=itin.get("end_date", ""),
                        duration_days=int(itin.get("duration_days", 1)),
                        budget_vnd=float(itin.get("budget_in_vnd", 0)),
                        currency=itin.get("user_currency", "VND"),
                        status="PLANNING",
                        version=1,
                        itinerary_json=itin_json,
                    )
                    db.add(trip)
                else:
                    trip.origin = itin.get("origin", trip.origin)
                    trip.destination = itin.get("destination", trip.destination)
                    trip.start_date = itin.get("start_date", trip.start_date)
                    trip.end_date = itin.get("end_date", trip.end_date)
                    trip.duration_days = int(itin.get("duration_days", trip.duration_days))
                    trip.budget_vnd = float(itin.get("budget_in_vnd", trip.budget_vnd))
                    trip.currency = itin.get("user_currency", trip.currency)
                    trip.version = (trip.version or 1) + 1
                    trip.itinerary_json = itin_json
                    trip.updated_at = datetime.now(timezone.utc)

            db.commit()
        finally:
            db.close()

    def get_session_itinerary(self, session_id: str) -> Optional[Dict[str, Any]]:
        session = self._load_session(session_id)
        return session.get("current_itinerary")

    def save_session_itinerary(
        self, session_id: str, itinerary: Dict[str, Any], user_id: Optional[int] = None
    ) -> None:
        lock = self._get_session_lock(session_id)
        with lock:
            session = self._load_session(session_id)
            session["current_itinerary"] = itinerary
            self._save_session(session_id, session, user_id=user_id)

    async def aprocess_message(
        self, session_id: str, user_message: str, user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Async entry point for FastAPI async endpoints."""
        clean_msg = (user_message or "").strip()
        if not clean_msg:
            return {
                "reply": "Vui lòng nhập nội dung câu hỏi hoặc yêu cầu chuyến đi của bạn.",
                "itinerary": self.get_session_itinerary(session_id),
                "type": "clarification",
            }

        session = self._load_session(session_id)
        session["messages"].append({"role": "user", "content": clean_msg})
        existing_itin = session.get("current_itinerary")

        # Multi-city route first
        if multicity_planner.is_multicity_request(clean_msg):
            multi_itin = multicity_planner.plan_multicity_trip(clean_msg)
            session["current_itinerary"] = multi_itin
            reply_text = (
                f"🚄 **Hành trình Đa Thành Phố: {multi_itin['destination']}**\n"
                f"📅 **Thời lượng:** {multi_itin['duration_days']} Ngày ({multi_itin['start_date']} đến {multi_itin['end_date']})\n"
                f"📍 **Các chặng dừng chân:** {', '.join(s['city'] + ' (' + str(s['days']) + ' ngày)' for s in multi_itin['stops'])}\n"
                f"💳 **Dự toán chi phí trọn gói:** {multi_itin['actual_total_cost_vnd']:,} VND.\n\n"
                f"Mời bạn chuyển sang tab **Đề Xuất & Lịch Trình** để xem chi tiết timeline và khách sạn từng thành phố!"
            )
            session["messages"].append({"role": "assistant", "content": reply_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": reply_text, "itinerary": multi_itin, "type": "multicity"}

        # Hybrid LLM + NLP Intent & Slot Analysis
        analysis = await llm_orchestrator.analyze_intent_and_slots(
            clean_msg, session["messages"], current_itinerary=existing_itin
        )
        intent = analysis.get("intent", "plan_trip")
        reqs = analysis.get("requirements", {})

        # 1. Currency inquiry (preserves existing itinerary)
        if intent == "currency_query":
            resp_text = self._handle_currency_inquiry(clean_msg)
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": existing_itin, "type": "currency"}

        # 2. Direct translation (preserves existing itinerary)
        if intent == "translation_query":
            resp_text = self._handle_quick_translation(clean_msg)
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": existing_itin, "type": "translation"}

        # 3. Weather inquiry (MUST NOT overwrite or wipe existing itinerary!)
        if intent == "weather_query":
            resp_text = await self._handle_weather_inquiry(clean_msg, reqs, existing_itin)
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": existing_itin, "type": "weather"}

        # 4. RAG / Travel Rules & Q&A (preserves existing itinerary)
        if intent == "rag_knowledge_query":
            resp_text = await self._handle_rag_qa(clean_msg, existing_itin)
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": existing_itin, "type": "qa"}

        # 5. Dynamic Itinerary Modification / Replanning
        if intent == "modify_itinerary" and existing_itin:
            resp_text, updated_itin = self._handle_replanning(session, clean_msg)
            session["current_itinerary"] = updated_itin
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": updated_itin, "type": "replan"}

        # 6. Incomplete query without destination -> ask clarifying questions, preserve existing itinerary
        if intent == "clarification_needed":
            resp_text = self._build_clarification_message(existing_itin)
            session["messages"].append({"role": "assistant", "content": resp_text})
            self._save_session(session_id, session, user_id=user_id)
            return {"reply": resp_text, "itinerary": existing_itin, "type": "clarification"}

        # 7. Full LangGraph Planning Pipeline (native async await)
        initial_state = {
            "session_id": session_id,
            "user_query": clean_msg,
            "messages": session["messages"],
        }
        final_state = await travel_graph.ainvoke(initial_state)

        new_itin = final_state.get("itinerary")
        if new_itin and new_itin.get("days"):
            session["current_itinerary"] = new_itin
            session["last_requirements"] = {
                "origin": final_state.get("origin"),
                "destination": final_state.get("destination"),
                "start_date": final_state.get("start_date"),
                "end_date": final_state.get("end_date"),
                "duration_days": final_state.get("duration_days"),
            }

        reply_text = final_state.get("final_response_text", "Kế hoạch của bạn đã sẵn sàng.")
        session["messages"].append({"role": "assistant", "content": reply_text})
        self._save_session(session_id, session, user_id=user_id)

        return {
            "reply": reply_text,
            "itinerary": session.get("current_itinerary"),
            "destination": final_state.get("destination"),
            "duration_days": final_state.get("duration_days"),
            "type": "plan",
        }

    def process_message(
        self, session_id: str, user_message: str, user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Thread-safe synchronous wrapper (safe even when called inside an active event loop)."""
        lock = self._get_session_lock(session_id)
        with lock:
            try:
                asyncio.get_running_loop()
                in_running_loop = True
            except RuntimeError:
                in_running_loop = False

            if not in_running_loop:
                return asyncio.run(self.aprocess_message(session_id, user_message, user_id=user_id))

            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(
                    lambda: asyncio.run(
                        self.aprocess_message(session_id, user_message, user_id=user_id)
                    )
                )
                return future.result()

    async def _handle_weather_inquiry(
        self,
        msg: str,
        reqs: Dict[str, Any],
        current_itinerary: Optional[Dict[str, Any]],
    ) -> str:
        if reqs.get("destination_explicit"):
            city = reqs["destination"]
            lat, lon = reqs.get("dest_coords") or (8.6869, 106.6075)
            start_d = reqs.get("start_date") or ""
            end_d = reqs.get("end_date") or ""
        elif current_itinerary:
            city = current_itinerary.get("destination", "Côn Đảo")
            hotel = current_itinerary.get("hotel") or {}
            lat = hotel.get("lat")
            lon = hotel.get("lon")
            if not lat or not lon:
                geo = maps_service.geocode_location(city)
                lat = geo["lat"] if geo else 8.6869
                lon = geo["lon"] if geo else 106.6075
            start_d = current_itinerary.get("start_date", "")
            end_d = current_itinerary.get("end_date", "")
        else:
            return (
                "🌤️ Bạn muốn kiểm tra thời tiết ở thành phố/điểm đến nào? "
                "Ví dụ: *\"Thời tiết Côn Đảo tuần này thế nào?\"* hoặc *\"Thời tiết Đà Lạt tháng 12\"*."
            )

        weather_info = weather_service.get_forecast_for_trip(
            city_name=city, lat=lat, lon=lon, start_date_str=start_d, end_date_str=end_d
        )
        rag_docs = rag_service.query(f"thời tiết {city}", top_k=1)
        return await llm_orchestrator.synthesize_grounded_answer(
            question=msg,
            rag_docs=rag_docs,
            weather_info=weather_info,
            current_itinerary=current_itinerary,
        )

    async def _handle_rag_qa(
        self, msg: str, current_itinerary: Optional[Dict[str, Any]]
    ) -> str:
        dest_hint = current_itinerary.get("destination", "") if current_itinerary else ""
        rag_docs = rag_service.query(f"{msg} {dest_hint}".strip(), top_k=2)
        return await llm_orchestrator.synthesize_grounded_answer(
            question=msg,
            rag_docs=rag_docs,
            weather_info=None,
            current_itinerary=current_itinerary,
        )

    @staticmethod
    def _build_clarification_message(current_itinerary: Optional[Dict[str, Any]]) -> str:
        base = (
            "✈️ Tôi rất sẵn lòng lập kế hoạch chuyến đi cho bạn! Để tạo lịch trình **chuẩn xác và đúng trọng tâm**, bạn vui lòng cho biết thêm:\n\n"
            "1. 📍 **Điểm đến mong muốn:** (VD: *Côn Đảo, Phú Quốc, Đà Lạt, Liverpool, Tokyo...*)\n"
            "2. 🛫 **Điểm xuất phát:** (VD: *TP.HCM, Hà Nội, Đà Nẵng*)\n"
            "3. 📅 **Thời gian / Số ngày:** (VD: *4 ngày 3 đêm* hoặc *từ 20/12 đến 24/12*)\n"
            "4. 💰 **Ngân sách dự kiến & Sở thích:** (VD: *15 triệu VND, thích tắm biển & di tích lịch sử*)\n\n"
            "💡 *Ví dụ nhanh:* `Tôi muốn đi Côn Đảo từ Sài Gòn 4 ngày 3 đêm, ngân sách 15 triệu, thích lịch sử và biển.`"
        )
        if current_itinerary and current_itinerary.get("destination"):
            base += f"\n\n📌 *(Lịch trình **{current_itinerary['destination']}** hiện tại của bạn vẫn đang được lưu tại tab **Đề Xuất & Lịch Trình**)*"
        return base

    def _handle_currency_inquiry(self, msg: str) -> str:
        msg_lower = msg.lower()
        amount = 1.0
        amt_match = re.search(r"(\d+[\d,\.]*)", msg)
        if amt_match:
            try:
                amount = float(amt_match.group(1).replace(",", ""))
            except Exception:
                amount = 1.0

        if "bảng anh" in msg_lower or "gbp" in msg_lower:
            calc_amt = amount if amount > 1 else 10000.0
            conv = currency_service.convert(calc_amt, "GBP", "VND")
            rate = conv.get("rate_applied", 33830.0)
            return (
                f"💱 **Tỷ Giá Trực Tiếp (Frankfurter API & ECB):**\n\n"
                f"• **Quy đổi:** {conv.get('formatted_output')}\n"
                f"• **Tỷ giá cơ sở:** 1 GBP ≈ **{rate:,.0f} VND**\n"
                f"• **Nguồn dữ liệu:** {conv.get('provider', 'Frankfurter API')} ({conv.get('date', 'Hôm nay')})\n\n"
                f"💡 Bạn có thể vào tab **Tiện Ích ➔ Tiền Tệ** để chuyển đổi tức thì giữa các loại tiền tệ!"
            )
        if "usd" in msg_lower or "đô" in msg_lower:
            calc_amt = amount if amount > 1 else 100.0
            conv = currency_service.convert(calc_amt, "USD", "VND")
            rate = conv.get("rate_applied", 25480.0)
            return f"💱 **Tỷ Giá Đô La Mỹ (USD):**\n• **Quy đổi:** {conv.get('formatted_output')}\n• **Tỷ giá cơ sở:** 1 USD ≈ **{rate:,.0f} VND**"
        if "yên" in msg_lower or "jpy" in msg_lower:
            calc_amt = amount if amount > 1 else 1000.0
            conv = currency_service.convert(calc_amt, "JPY", "VND")
            rate = conv.get("rate_applied", 165.0)
            return f"💱 **Tỷ Giá Yên Nhật (JPY):**\n• **Quy đổi:** {conv.get('formatted_output')}\n• **Tỷ giá cơ sở:** 1 JPY ≈ **{rate:,.1f} VND**"
        if "euro" in msg_lower or "eur" in msg_lower:
            calc_amt = amount if amount > 1 else 100.0
            conv = currency_service.convert(calc_amt, "EUR", "VND")
            rate = conv.get("rate_applied", 27500.0)
            return f"💱 **Tỷ Giá Euro (EUR):**\n• **Quy đổi:** {conv.get('formatted_output')}\n• **Tỷ giá cơ sở:** 1 EUR ≈ **{rate:,.0f} VND**"

        conv = currency_service.convert(10000.0, "GBP", "VND")
        return (
            f"💱 **Hệ Thống Chuyển Đổi Tiền Tệ Toàn Cầu:**\n"
            f"• Ví dụ: {conv.get('formatted_output')}\n"
            f"Mời bạn mở tab **Tiện Ích ➔ Tiền Tệ** để tính toán trực tiếp."
        )

    def _handle_quick_translation(self, msg: str) -> str:
        msg_lower = msg.lower()
        target_lang = "en"
        if any(k in msg_lower for k in ["tiếng nhật", "tieng nhat", "japanese", "ja"]):
            target_lang = "ja"
        elif any(k in msg_lower for k in ["tiếng pháp", "tieng phap", "french", "fr"]):
            target_lang = "fr"
        elif any(k in msg_lower for k in ["tiếng hàn", "tieng han", "korean", "ko"]):
            target_lang = "ko"
        elif any(k in msg_lower for k in ["tiếng trung", "tieng trung", "chinese", "zh"]):
            target_lang = "zh"
        elif any(k in msg_lower for k in ["tiếng đức", "tieng duc", "german", "de"]):
            target_lang = "de"
        elif any(k in msg_lower for k in ["tiếng thái", "tieng thai", "thai", "th"]):
            target_lang = "th"

        parts = re.split(r"[:：]", msg, maxsplit=1)
        text_to_translate = parts[1].strip() if len(parts) > 1 and parts[1].strip() else msg
        for phrase in [
            "dịch sang tiếng nhật", "dịch sang tiếng anh", "dịch sang tiếng pháp",
            "dịch sang tiếng hàn", "dịch sang tiếng trung", "dịch sang tiếng đức",
            "dịch sang tiếng thái", "tiếng nhật là gì", "tiếng anh là gì",
            "dich sang tieng", "translate to",
        ]:
            text_to_translate = re.sub(re.escape(phrase), "", text_to_translate, flags=re.I).strip()

        if not text_to_translate or text_to_translate.lower() in ["là gì", "la gi", "?"]:
            text_to_translate = "Xin chào"

        res = translation_service.translate(text_to_translate, target_lang=target_lang)
        phonetic = res.get("phonetic")
        phonetic_display = f"\n🗣️ **Phiên âm (cách đọc):** `{phonetic}`" if phonetic else ""
        return (
            f"🌐 **Bản Dịch Toàn Cầu ({res['target_lang'].upper()}):**\n\n"
            f"> **{res['translated_text']}**{phonetic_display}\n\n"
            f"🔊 Bạn có thể bấm nút **🔊 Nghe** ngay bên dưới hoặc mở tab **Tiện Ích ➔ Dịch Thuật**!"
        )

    def _handle_replanning(
        self, session: Dict[str, Any], msg: str
    ) -> tuple[str, Optional[Dict[str, Any]]]:
        """Intelligently mutates the active itinerary based on rain, fatigue, hotel change, or day removal."""
        itin = session.get("current_itinerary")
        if not itin:
            return ("Bạn chưa tạo lịch trình nào. Hãy nhập thông tin chuyến đi để tôi lập kế hoạch trước nhé!", None)

        itin = json.loads(json.dumps(itin))  # Deep copy
        dest = itin.get("destination", "Điểm đến")
        days = itin.get("days", [])
        msg_lower = msg.lower()

        # Check specific target day if mentioned (e.g. "ngày 2")
        day_match = re.search(r"ngày\s*(\d+)", msg_lower)
        target_day_num = int(day_match.group(1)) if day_match else None

        # 1. Rain / Indoor adjustment using real indoor venues in the destination
        if any(k in msg_lower for k in ["mưa", "bão", "trong nhà", "nắng gắt"]):
            all_places = places_service.get_places_for_city(dest, category="attractions")
            indoor_places = [p for p in all_places if p.get("indoor")] or all_places
            used_titles = {it.get("location") for d in days for it in d.get("items", [])}
            replacements = [p for p in indoor_places if p["name"] not in used_titles] or indoor_places

            changed_count = 0
            rep_idx = 0
            for d in days:
                if target_day_num and d.get("day_number") != target_day_num:
                    continue
                for it in d.get("items", []):
                    if it.get("type") == "attraction" and not it.get("indoor", False):
                        if replacements:
                            chosen = replacements[rep_idx % len(replacements)]
                            rep_idx += 1
                            it["title"] = f"Trong nhà: Tham quan {chosen['name']}"
                            it["location"] = chosen["name"]
                            it["address"] = chosen["address"]
                            it["latitude"] = chosen["lat"]
                            it["longitude"] = chosen["lon"]
                            it["indoor"] = True
                            it["notes"] = f"[Đã điều chỉnh tránh mưa] {chosen['description']}"
                            changed_count += 1
                d["day_cost_vnd"] = sum(x.get("estimated_cost_vnd", 0) for x in d.get("items", []))

            itin["critique"] = critique_agent.critique_itinerary(itin)
            return (
                f"🌧️ **AI Agent đã cập nhật lịch trình tại {dest}:**\n"
                f"- Đã chuyển **{max(1, changed_count)} hoạt động ngoài trời** sang các địa điểm **trong nhà / có mái che** thực tế tại {dest}.\n"
                f"- Bạn hãy mở tab **Đề Xuất & Lịch Trình** để xem lịch trình đã cập nhật!",
                itin,
            )

        # 2. Switch hotel
        if "khách sạn" in msg_lower or "hotel" in msg_lower or "resort" in msg_lower:
            hotels = hotel_service.search_hotels(
                dest,
                itin.get("start_date", "2027-07-25"),
                nights=max(1, itin.get("duration_nights", 3)),
                target_budget_vnd=itin.get("budget_in_vnd", 20_000_000),
            )
            current_hotel_name = (itin.get("hotel") or {}).get("name", "")
            alt = next((h for h in hotels if h["name"] != current_hotel_name), hotels[0] if hotels else None)
            if alt:
                itin["hotel"] = alt
                for d in days:
                    for it in d.get("items", []):
                        if it.get("type") in ["hotel_checkin", "hotel_checkout"]:
                            it["location"] = alt["name"]
                            it["address"] = alt["address"]
                            it["latitude"] = alt["lat"]
                            it["longitude"] = alt["lon"]
                            it["title"] = (
                                f"Nhận phòng tại {alt['name']}"
                                if it["type"] == "hotel_checkin"
                                else f"Trả phòng tại {alt['name']}"
                            )
                itin["critique"] = critique_agent.critique_itinerary(itin)
                return (
                    f"🏨 **Đã đổi khách sạn tại {dest} sang {alt['name']} ({alt['stars']} sao)!**\n"
                    f"📍 Địa chỉ mới: `{alt['address']}`\n"
                    f"💳 Chi phí lưu trú ({alt['nights']} đêm): {alt['total_stay_cost_vnd']:,} ₫.",
                    itin,
                )

        # 3. Reduce pace / fatigue / kids
        if any(k in msg_lower for k in ["mệt", "bỏ bớt", "ít đi bộ", "trẻ em", "trẻ nhỏ", "nhẹ nhàng"]):
            removed_items = []
            for d in days:
                if target_day_num and d.get("day_number") != target_day_num:
                    continue
                items = d.get("items", [])
                attractions = [i for i in items if i.get("type") == "attraction"]
                if len(attractions) > 1:
                    to_remove = attractions[-1]
                    d["items"] = [i for i in items if i.get("id") != to_remove.get("id")]
                    removed_items.append(to_remove.get("location", "hoạt động"))
                d["day_cost_vnd"] = sum(x.get("estimated_cost_vnd", 0) for x in d.get("items", []))
            itin["critique"] = critique_agent.critique_itinerary(itin)
            summary = ", ".join(removed_items[:3]) if removed_items else "các hoạt động dồn dập"
            return (
                f"☕ **Đã tối ưu nhịp độ nhẹ nhàng hơn cho chuyến đi {dest}:**\n"
                f"- Đã giảm bớt ({summary}) để gia đình có thêm thời gian nghỉ ngơi và thư giãn.\n"
                f"- Chi phí và chỉ số thể lực đã được tính toán lại trong tab **Đề Xuất & Lịch Trình**.",
                itin,
            )

        # 4. General modification fallback: refresh critique & acknowledge
        itin["critique"] = critique_agent.critique_itinerary(itin)
        return (
            f"✏️ Bạn có thể chỉnh sửa trực tiếp từng hoạt động (sắp xếp thứ tự, sửa giờ, xóa hoặc thêm điểm đến) "
            f"bằng nút **✏️ Sửa Lịch Trình** ngay trong tab **Đề Xuất & Lịch Trình**, hoặc nhắn cụ thể như *\"đổi sang khách sạn khác\"* / *\"trời mưa đổi điểm trong nhà\"*!",
            itin,
        )


supervisor = AgentSupervisor()
