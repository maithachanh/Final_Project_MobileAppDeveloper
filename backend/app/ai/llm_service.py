"""
Hybrid LLM + Grounded NLP Orchestration Service.
- When OPENAI_API_KEY is configured, uses OpenAI Structured Outputs (JSON mode)
  for deep intent routing, natural language constraint extraction, and grounded Q&A.
- When OPENAI_API_KEY is unset (or unavailable), uses a deterministic multi-intent
  NLP engine that never hallucinates fake cities/flights/prices and cleanly preserves
  active itinerary state on conversational queries (weather, RAG, currency, translation).
"""
import os
import re
import json
from typing import Dict, Any, List, Optional

from app.ai.date_parser import extract_full_trip_requirements
from app.services.airport_db import normalize_geo_text


class LLMOrchestrator:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
        self._async_client = None

    def _get_client(self):
        api_key = os.getenv("OPENAI_API_KEY", "").strip() or self.api_key
        if not api_key:
            return None
        if self._async_client is None:
            try:
                from openai import AsyncOpenAI

                kwargs: Dict[str, Any] = {"api_key": api_key, "timeout": 12.0}
                if self.base_url:
                    kwargs["base_url"] = self.base_url
                self._async_client = AsyncOpenAI(**kwargs)
            except Exception:
                return None
        return self._async_client

    async def analyze_intent_and_slots(
        self,
        user_message: str,
        history: List[Dict[str, str]],
        current_itinerary: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Classify user intent and extract grounded travel slots.
        Intents:
          - currency_query
          - translation_query
          - weather_query
          - rag_knowledge_query
          - modify_itinerary
          - multicity_plan
          - clarification_needed
          - plan_trip
        """
        heuristic = self._heuristic_analyze(user_message, current_itinerary)
        client = self._get_client()
        if not client:
            return heuristic

        try:
            active_dest = current_itinerary.get("destination") if current_itinerary else None
            sys_prompt = (
                "You are a precise travel NLU router. Classify the user message into one intent: "
                "currency_query, translation_query, weather_query, rag_knowledge_query, "
                "modify_itinerary, multicity_plan, clarification_needed, or plan_trip. "
                "Rules: "
                "1) If the user asks about weather/temperature/rain forecast without asking to change the itinerary, return weather_query. "
                "2) If there is an active itinerary and the user asks to change/swap/remove/add/adjust activities or hotels (including because of rain/fatigue/kids), return modify_itinerary. "
                "3) If the user asks travel rules, liquids, visa, baggage, tips, or general destination advice, return rag_knowledge_query. "
                "4) If the user asks to plan a trip WITHOUT naming any destination (e.g. 'Tôi muốn đi du lịch'), return clarification_needed. "
                "5) Never invent a fake destination like Liverpool or Tokyo if the user didn't mention it! "
                "Return strict JSON with keys: intent, destination, origin, duration_days, preferences (list), modification_action."
            )
            recent_hist = history[-4:] if history else []
            user_ctx = {
                "message": user_message,
                "active_itinerary_destination": active_dest,
                "recent_messages": recent_hist,
            }
            resp = await client.chat.completions.create(
                model=self.model,
                temperature=0.1,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": json.dumps(user_ctx, ensure_ascii=False)},
                ],
            )
            parsed = json.loads(resp.choices[0].message.content or "{}")
            intent = parsed.get("intent") or heuristic["intent"]
            if (
                intent in {"plan_trip", "multicity_plan"}
                and not heuristic["requirements"].get("destination_explicit")
            ):
                intent = "clarification_needed"
            merged = dict(heuristic)
            merged["intent"] = intent
            merged["llm_modification_action"] = parsed.get("modification_action")
            merged["used_llm"] = True
            return merged
        except Exception:
            return heuristic

    def _heuristic_analyze(
        self,
        user_message: str,
        current_itinerary: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        msg = (user_message or "").strip()
        msg_lower = msg.lower()
        norm = normalize_geo_text(msg)
        reqs = extract_full_trip_requirements(msg)
        has_active_itin = bool(current_itinerary and current_itinerary.get("days"))

        # 1. Currency inquiry
        if any(
            k in msg_lower
            for k in ["tỷ giá", "ty gia", "đổi tiền", "doi tien", "bao nhiêu vnd", "bao nhieu vnd", "exchange rate", "quy đổi tiền"]
        ):
            return {"intent": "currency_query", "requirements": reqs, "used_llm": False}

        # 2. Direct translation inquiry
        if any(k in msg_lower for k in ["dịch sang tiếng", "dich sang tieng", "translate to", "tiếng nhật là gì", "tieng nhat la gi"]):
            return {"intent": "translation_query", "requirements": reqs, "used_llm": False}

        # 3. Modification request on existing itinerary
        mod_verbs = ["đổi", "doi", "thay", "chuyển", "chuyen", "bỏ", "bo bot", "bớt", "thêm", "them", "sửa", "sua", "replan", "dời", "giảm", "nhẹ hơn", "tránh đi bộ"]
        if has_active_itin and any(v in msg_lower or v in norm for v in mod_verbs):
            # Make sure it's not a currency change ("đổi tiền") already caught above
            return {"intent": "modify_itinerary", "requirements": reqs, "used_llm": False}

        # 4. Weather inquiry (MUST NOT wipe active itinerary!)
        weather_kw = [
            "thời tiết", "thoi tiet", "weather", "dự báo", "du bao",
            "nhiệt độ", "nhiet do", "bao nhiêu độ", "bao nhieu do",
            "có mưa không", "co mua khong", "trời mưa", "troi mua",
            "nắng không", "nang khong", "mùa mưa", "mua mua", "bão", "khí hậu", "khi hau"
        ]
        # Only route to weather_query if user is NOT explicitly planning a full multi-day trip with dates/budget
        has_trip_plan_markers = bool(
            re.search(r"\d+\s*(?:ngày|ngay|days|củ|triệu|tr|gbp|usd|bảng)", msg_lower)
            or any(p in msg_lower for p in ["lập kế hoạch", "lap ke hoach", "lịch trình", "lich trinh", "muốn đi từ", "muon di tu"])
        )
        if any(k in msg_lower or k in norm for k in weather_kw) and not has_trip_plan_markers:
            return {"intent": "weather_query", "requirements": reqs, "used_llm": False}

        # 5. RAG / Travel Knowledge Q&A (liquids, visa, luggage, passport, tips, greetings/help)
        rag_kw = [
            "chất lỏng", "chat long", "đồ lỏng", "do long", "100ml", "hành lý", "hanh ly",
            "xách tay", "xach tay", "visa", "thị thực", "thi thuc", "hộ chiếu", "ho chieu",
            "tiền tip", "tien tip", "quy định", "quy dinh", "chuẩn bị", "chuan bi",
            "lưu ý", "luu y", "khẩn cấp", "khan cap", "đại sứ quán", "suica", "subway",
            "mặc gì", "mac gi", "cách di chuyển", "cach di chuyen"
        ]
        if any(k in msg_lower or k in norm for k in rag_kw) and not has_trip_plan_markers:
            return {"intent": "rag_knowledge_query", "requirements": reqs, "used_llm": False}

        # 6. Incomplete / vague trip prompt without explicit destination
        if not reqs.get("destination_explicit"):
            # Check if it's a greeting or open-ended question
            if any(g in norm for g in ["xin chao", "hello", "hi", "chao ban", "tu van", "goi y", "di dau", "du lich"]) or len(norm.split()) <= 6:
                return {"intent": "clarification_needed", "requirements": reqs, "used_llm": False}
            return {"intent": "clarification_needed", "requirements": reqs, "used_llm": False}

        # 7. Full trip planning
        return {"intent": "plan_trip", "requirements": reqs, "used_llm": False}

    async def synthesize_grounded_answer(
        self,
        question: str,
        rag_docs: List[Dict[str, Any]],
        weather_info: Optional[Dict[str, Any]] = None,
        current_itinerary: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Use OpenAI (when key is configured) over grounded RAG/Weather facts, or clean structured prose."""
        client = self._get_client()
        if not client:
            parts = []
            if rag_docs:
                parts.append(f"📚 **Thông tin tham khảo từ Cơ sở Tri thức Du lịch (ChromaDB):**")
                for doc in rag_docs[:2]:
                    parts.append(f"• **{doc.get('title', '')}:** {doc.get('content', '')}")
            if weather_info:
                parts.append(self.format_weather_reply(weather_info))
            if current_itinerary:
                parts.append(
                    f"\n📌 *(Lịch trình hiện tại đi **{current_itinerary.get('destination')}** của bạn vẫn được giữ nguyên tại tab **Đề Xuất & Lịch Trình**)*"
                )
            return "\n".join(parts) if parts else "Tôi sẵn sàng giải đáp các thông tin du lịch cho bạn!"

        try:
            ctx = {
                "question": question,
                "rag_facts": [{"title": d.get("title"), "content": d.get("content")} for d in rag_docs[:3]],
                "weather_facts": weather_info,
                "active_destination": current_itinerary.get("destination") if current_itinerary else None,
            }
            resp = await client.chat.completions.create(
                model=self.model,
                temperature=0.3,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Bạn là trợ lý du lịch thông minh. Trả lời bằng tiếng Việt rõ ràng, súc tích, "
                            "CHỈ dựa vào dữ liệu xác thực được cung cấp trong JSON (RAG & Weather), không tự bịa thêm giá cả hay địa điểm không có thật."
                        ),
                    },
                    {"role": "user", "content": json.dumps(ctx, ensure_ascii=False)},
                ],
            )
            answer = (resp.choices[0].message.content or "").strip()
            if current_itinerary:
                answer += f"\n\n📌 *(Lịch trình **{current_itinerary.get('destination')}** đang xem của bạn vẫn được giữ nguyên vẹn!)*"
            return answer
        except Exception:
            return self.format_weather_reply(weather_info) if weather_info else (rag_docs[0]["content"] if rag_docs else "")

    @staticmethod
    def format_weather_reply(weather_info: Optional[Dict[str, Any]]) -> str:
        if not weather_info:
            return "Hiện chưa lấy được dữ liệu thời tiết cho điểm đến này."
        city = weather_info.get("city", "Điểm đến")
        src = weather_info.get("source", "Open-Meteo")
        forecasts = weather_info.get("daily_forecasts", {})
        seasonal = weather_info.get("seasonal_alert")

        lines = [f"🌤️ **Dự báo Thời tiết tại {city}** *(Nguồn: {src})*:"]
        if forecasts:
            for dt_str in sorted(forecasts.keys())[:4]:
                item = forecasts[dt_str]
                lines.append(
                    f"• **{dt_str}:** {item.get('condition')} • Nhiệt độ ~{item.get('temp_c')}°C • Xác suất mưa {item.get('rain_probability', 0)}%"
                )
        else:
            lines.append("• Hiện nằm ngoài khung dự báo ngắn hạn 16 ngày; áp dụng phân tích khí hậu theo mùa.")

        if seasonal:
            lines.append(f"\n⚠️ **Lưu ý theo mùa:** {seasonal.get('warning')}")
            lines.append(f"🏛️ **Gợi ý điểm trong nhà:** {seasonal.get('indoor_recommendation')}")

        return "\n".join(lines)


llm_orchestrator = LLMOrchestrator()
