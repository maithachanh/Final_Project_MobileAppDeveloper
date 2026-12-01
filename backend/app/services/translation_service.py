"""
Universal Translation, High-Accuracy OCR (OpenAI Vision / RapidOCR / OCR.Space Engine 2),
and Neural Text-To-Speech Service (edge-tts + gTTS MP3 audio synthesis).
"""
import io
import os
import re
import json
import base64
import hashlib
import urllib.parse
from typing import Dict, Any, List, Optional
import requests

SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
    "vi": {"name": "Vietnamese", "name_vi": "Tiếng Việt", "native": "Tiếng Việt", "flag": "🇻🇳"},
    "en": {"name": "English", "name_vi": "Tiếng Anh", "native": "English", "flag": "🇬🇧"},
    "fr": {"name": "French", "name_vi": "Tiếng Pháp", "native": "Français", "flag": "🇫🇷"},
    "ja": {"name": "Japanese", "name_vi": "Tiếng Nhật", "native": "日本語", "flag": "🇯🇵"},
    "ko": {"name": "Korean", "name_vi": "Tiếng Hàn", "native": "한국어", "flag": "🇰🇷"},
    "zh": {"name": "Chinese (Simplified)", "name_vi": "Tiếng Trung (Giản thể)", "native": "中文", "flag": "🇨🇳"},
    "zh-TW": {"name": "Chinese (Traditional)", "name_vi": "Tiếng Trung (Phồn thể)", "native": "繁體中文", "flag": "🇹🇼"},
    "es": {"name": "Spanish", "name_vi": "Tiếng Tây Ban Nha", "native": "Español", "flag": "🇪🇸"},
    "de": {"name": "German", "name_vi": "Tiếng Đức", "native": "Deutsch", "flag": "🇩🇪"},
    "it": {"name": "Italian", "name_vi": "Tiếng Ý", "native": "Italiano", "flag": "🇮🇹"},
    "ru": {"name": "Russian", "name_vi": "Tiếng Nga", "native": "Русский", "flag": "🇷🇺"},
    "th": {"name": "Thai", "name_vi": "Tiếng Thái", "native": "ไทย", "flag": "🇹🇭"},
    "id": {"name": "Indonesian", "name_vi": "Tiếng Indonesia", "native": "Bahasa Indonesia", "flag": "🇮🇩"},
    "ms": {"name": "Malay", "name_vi": "Tiếng Mã Lai", "native": "Bahasa Melayu", "flag": "🇲🇾"},
    "ar": {"name": "Arabic", "name_vi": "Tiếng Ả Rập", "native": "العربية", "flag": "🇸🇦"},
    "pt": {"name": "Portuguese", "name_vi": "Tiếng Bồ Đào Nha", "native": "Português", "flag": "🇵🇹"},
    "nl": {"name": "Dutch", "name_vi": "Tiếng Hà Lan", "native": "Nederlands", "flag": "🇳🇱"},
    "hi": {"name": "Hindi", "name_vi": "Tiếng Hindi", "native": "हिन्दी", "flag": "🇮🇳"},
    "tr": {"name": "Turkish", "name_vi": "Tiếng Thổ Nhĩ Kỳ", "native": "Türkçe", "flag": "🇹🇷"},
    "pl": {"name": "Polish", "name_vi": "Tiếng Ba Lan", "native": "Polski", "flag": "🇵🇱"},
    "sv": {"name": "Swedish", "name_vi": "Tiếng Thụy Điển", "native": "Svenska", "flag": "🇸🇪"},
    "el": {"name": "Greek", "name_vi": "Tiếng Hy Lạp", "native": "Ελληνικά", "flag": "🇬🇷"},
    "cs": {"name": "Czech", "name_vi": "Tiếng Séc", "native": "Čeština", "flag": "🇨🇿"},
    "da": {"name": "Danish", "name_vi": "Tiếng Đan Mạch", "native": "Dansk", "flag": "🇩🇰"},
    "fi": {"name": "Finnish", "name_vi": "Tiếng Phần Lan", "native": "Suomi", "flag": "🇫🇮"},
    "no": {"name": "Norwegian", "name_vi": "Tiếng Na Uy", "native": "Norsk", "flag": "🇳🇴"},
    "hu": {"name": "Hungarian", "name_vi": "Tiếng Hungary", "native": "Magyar", "flag": "🇭🇺"},
    "uk": {"name": "Ukrainian", "name_vi": "Tiếng Ukraina", "native": "Українська", "flag": "🇺🇦"},
    "ro": {"name": "Romanian", "name_vi": "Tiếng Romania", "native": "Română", "flag": "🇷🇴"},
    "he": {"name": "Hebrew", "name_vi": "Tiếng Do Thái", "native": "עברית", "flag": "🇮🇱"},
    "km": {"name": "Khmer", "name_vi": "Tiếng Khmer", "native": "ភាសាខ្មែរ", "flag": "🇰🇭"},
    "lo": {"name": "Lao", "name_vi": "Tiếng Lào", "native": "ພາສາລາວ", "flag": "🇱🇦"},
    "my": {"name": "Burmese", "name_vi": "Tiếng Myanmar", "native": "မြန်မာဘာသာ", "flag": "🇲🇲"},
    "tl": {"name": "Tagalog (Filipino)", "name_vi": "Tiếng Philippines", "native": "Tagalog", "flag": "🇵🇭"},
}

EDGE_TTS_VOICES: Dict[str, str] = {
    "vi": "vi-VN-HoaiMyNeural",
    "en": "en-US-JennyNeural",
    "ja": "ja-JP-NanamiNeural",
    "fr": "fr-FR-DeniseNeural",
    "ko": "ko-KR-SunHiNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
    "zh-tw": "zh-TW-HsiaoChenNeural",
    "es": "es-ES-ElviraNeural",
    "de": "de-DE-KatjaNeural",
    "it": "it-IT-ElsaNeural",
    "ru": "ru-RU-SvetlanaNeural",
    "th": "th-TH-PremwadeeNeural",
    "id": "id-ID-GadisNeural",
    "ms": "ms-MY-YasminNeural",
    "ar": "ar-SA-ZariyahNeural",
    "pt": "pt-BR-FranciscaNeural",
    "nl": "nl-NL-ColetteNeural",
    "hi": "hi-IN-SwaraNeural",
    "tr": "tr-TR-EmelNeural",
    "pl": "pl-PL-AgnieszkaNeural",
}

OCR_SPACE_LANG_MAP: Dict[str, str] = {
    "vi": "vie",
    "en": "eng",
    "ja": "jpn",
    "ko": "kor",
    "zh": "chs",
    "zh-tw": "cht",
    "fr": "fre",
    "de": "ger",
    "es": "spa",
    "it": "ita",
    "ru": "rus",
    "th": "tha",
}

COMMON_ROMANIZATIONS = {
    "こんにちは": "Kon'nichiwa",
    "ありがとう": "Arigatō",
    "ありがとうございます": "Arigatōgozaimasu",
    "すみません": "Sumimasen",
    "おはようございます": "Ohayōgozaimasu",
    "こんばんは": "Konbanwa",
    "さようなら": "Sayōnara",
    "いくらですか": "Ikura desu ka",
    "トイレはどこですか": "Toire wa doko desu ka",
    "美味しい": "Oishii",
    "你好": "Nǐ hǎo",
    "谢谢": "Xièxiè",
    "再见": "Zàijiàn",
    "多少钱": "Duōshǎo qián",
    "안녕하세요": "annyeonghaseyo",
    "감사합니다": "gamsahamnida",
    "죄송합니다": "joesonghamnida",
    "Привет": "Privet",
    "Спасибо": "Spasibo",
    "สวัสดี": "Sawatdee",
    "ขอบคุณ": "Khop khun",
}


class TranslationService:
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._tts_cache: Dict[str, bytes] = {}
        self._rapidocr_engine = None

    def _get_rapidocr(self):
        if self._rapidocr_engine is None:
            try:
                from rapidocr_onnxruntime import RapidOCR

                self._rapidocr_engine = RapidOCR()
            except Exception:
                self._rapidocr_engine = False
        return self._rapidocr_engine if self._rapidocr_engine is not False else None

    @staticmethod
    def _build_backend_tts_url(text: str, lang: str) -> str:
        tts_lang = "zh" if lang.lower() == "zh-cn" else lang
        return f"/api/v1/translation/tts?lang={urllib.parse.quote(tts_lang)}&text={urllib.parse.quote(text[:300])}"

    def translate(self, text: str, target_lang: str = "en", source_lang: str = "auto") -> Dict[str, Any]:
        """Translate text using Google Translate engine with reliable phonetics and backend neural TTS URL."""
        if not text or not text.strip():
            return {
                "original_text": "",
                "translated_text": "",
                "phonetic": "",
                "audio_url": "",
                "source_lang": source_lang,
                "target_lang": target_lang,
                "detected_lang": source_lang,
            }

        clean_text = text.strip()
        cache_key = f"{source_lang}_{target_lang}_{clean_text}"
        if cache_key in self._cache:
            res = dict(self._cache[cache_key])
            res["cached"] = True
            return res

        try:
            encoded_query = urllib.parse.quote(clean_text)
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={source_lang}&tl={target_lang}&dt=t&dt=rm&q={encoded_query}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            resp = requests.get(url, headers=headers, timeout=6)
            if resp.status_code == 200:
                data = resp.json()
                translated_chunks = []
                phonetic = None
                if data and len(data) > 0 and data[0]:
                    for chunk in data[0]:
                        if chunk:
                            if chunk[0]:
                                translated_chunks.append(chunk[0])
                            if len(chunk) > 2 and chunk[2] and isinstance(chunk[2], str):
                                phonetic = chunk[2]
                            elif len(chunk) > 3 and chunk[3] and isinstance(chunk[3], str) and not phonetic:
                                phonetic = chunk[3]

                translated_text = "".join(translated_chunks) or clean_text
                if not phonetic:
                    phonetic = COMMON_ROMANIZATIONS.get(translated_text.strip("。！？.!? "))
                if not phonetic and target_lang in ["en", "fr", "es", "de", "it", "pt", "id", "ms", "vi"]:
                    phonetic = translated_text

                detected = data[2] if len(data) > 2 and isinstance(data[2], str) else source_lang
                tts_url = self._build_backend_tts_url(translated_text, target_lang)

                result = {
                    "original_text": clean_text,
                    "translated_text": translated_text,
                    "phonetic": phonetic or translated_text,
                    "audio_url": tts_url,
                    "google_tts_url": f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={target_lang}&q={urllib.parse.quote(translated_text)}",
                    "source_lang": source_lang,
                    "target_lang": target_lang,
                    "detected_lang": detected,
                    "cached": False,
                }
                self._cache[cache_key] = result
                return result
            raise RuntimeError(f"Google Translate status {resp.status_code}")
        except Exception as exc:
            fallback_text = clean_text
            phonetic_fallback = ""
            clean_lower = clean_text.lower().strip(" .!?")

            phrase_map = {
                "xin chào": {
                    "ja": ("こんにちは", "Kon'nichiwa"),
                    "en": ("Hello", "Hello"),
                    "fr": ("Bonjour", "Bonjour"),
                    "ko": ("안녕하세요", "annyeonghaseyo"),
                    "zh": ("你好", "Nǐ hǎo"),
                    "de": ("Guten Tag", "Guten Tag"),
                    "es": ("Hola", "Hola"),
                    "th": ("สวัสดี", "Sawatdee"),
                },
                "こんにちは": {
                    "vi": ("Xin chào", "Kon'nichiwa"),
                    "en": ("Hello", "Kon'nichiwa"),
                    "fr": ("Bonjour", "Kon'nichiwa"),
                },
                "cảm ơn": {
                    "ja": ("ありがとう", "Arigatō"),
                    "en": ("Thank you", "Thank you"),
                    "fr": ("Merci", "Merci"),
                    "ko": ("감사합니다", "gamsahamnida"),
                    "zh": ("谢谢", "Xièxiè"),
                    "th": ("ขอบคุณ", "Khop khun"),
                },
            }

            for key, translations in phrase_map.items():
                if key in clean_lower and target_lang in translations:
                    fallback_text, phonetic_fallback = translations[target_lang]
                    break

            if not phonetic_fallback:
                phonetic_fallback = COMMON_ROMANIZATIONS.get(
                    fallback_text.strip("。！？.!? "), fallback_text
                )

            fallback_result = {
                "original_text": clean_text,
                "translated_text": fallback_text,
                "phonetic": phonetic_fallback or fallback_text,
                "audio_url": self._build_backend_tts_url(fallback_text, target_lang),
                "source_lang": source_lang,
                "target_lang": target_lang,
                "detected_lang": source_lang,
                "error": str(exc),
            }
            self._cache[cache_key] = fallback_result
            return fallback_result

    async def synthesize_tts_audio(self, text: str, lang: str = "en") -> bytes:
        """
        Synthesize real MP3 audio bytes using Microsoft Edge Neural TTS (primary)
        with gTTS fallback, cached by (lang, text).
        """
        clean_text = (text or "").strip()[:500]
        if not clean_text:
            raise ValueError("Text for TTS must not be empty.")

        norm_lang = lang.lower().split("-")[0] if lang.lower() not in ["zh-tw", "zh-cn"] else lang.lower()
        cache_key = hashlib.sha256(f"{norm_lang}:{clean_text}".encode("utf-8")).hexdigest()
        if cache_key in self._tts_cache:
            return self._tts_cache[cache_key]

        # 1. Try edge-tts (crisp neural voices)
        voice = EDGE_TTS_VOICES.get(norm_lang, EDGE_TTS_VOICES.get(lang.lower(), "en-US-JennyNeural"))
        try:
            import edge_tts

            communicate = edge_tts.Communicate(clean_text, voice)
            buf = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk.get("type") == "audio" and chunk.get("data"):
                    buf.write(chunk["data"])
            audio_bytes = buf.getvalue()
            if len(audio_bytes) > 200:
                if len(self._tts_cache) > 200:
                    self._tts_cache.clear()
                self._tts_cache[cache_key] = audio_bytes
                return audio_bytes
        except Exception:
            pass

        # 2. Fallback to gTTS
        try:
            from gtts import gTTS

            g_lang = "zh-TW" if lang.lower() == "zh-tw" else ("zh-CN" if lang.lower().startswith("zh") else norm_lang)
            buf = io.BytesIO()
            tts = gTTS(text=clean_text, lang=g_lang)
            tts.write_to_fp(buf)
            audio_bytes = buf.getvalue()
            if len(audio_bytes) > 200:
                self._tts_cache[cache_key] = audio_bytes
                return audio_bytes
        except Exception as exc:
            raise RuntimeError(f"TTS synthesis failed: {exc}")

        raise RuntimeError("TTS returned empty audio stream.")

    @staticmethod
    def _clean_ocr_text(raw_text: str) -> str:
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in raw_text.splitlines()]
        # Drop stray single-punctuation noise lines
        filtered = [ln for ln in lines if ln and any(ch.isalnum() for ch in ln)]
        return "\n".join(filtered).strip()

    @staticmethod
    def _prepare_image_bytes(image_base64: str) -> bytes:
        clean_b64 = image_base64.split("base64,", 1)[1] if "base64," in image_base64 else image_base64
        raw_bytes = base64.b64decode(clean_b64)
        try:
            from PIL import Image, ImageOps

            img = Image.open(io.BytesIO(raw_bytes))
            img = ImageOps.exif_transpose(img).convert("RGB")
            max_side = 1600
            if max(img.size) > max_side:
                img.thumbnail((max_side, max_side))
            out = io.BytesIO()
            img.save(out, format="JPEG", quality=88)
            return out.getvalue()
        except Exception:
            return raw_bytes

    def translate_image_ocr(
        self,
        image_base64: Optional[str] = None,
        sample_type: Optional[str] = None,
        target_lang: str = "vi",
        source_lang: str = "auto",
    ) -> Dict[str, Any]:
        """
        Accurate multi-tier Camera/Gallery OCR & Translation:
        1. Preset sample demos (if sample_type specified)
        2. OpenAI Vision (if OPENAI_API_KEY configured)
        3. Local RapidOCR (fast offline neural OCR)
        4. OCR.Space Engine 2 (proper language mapping & compressed JPEG)
        Never fabricates fake Japanese greetings if an uploaded image has no readable text!
        """
        extracted_text = ""
        context_label = "Ảnh chụp thực tế"
        ocr_engine_used = "sample"

        sample_db = {
            "japanese_greeting": {
                "text": "こんにちは",
                "label": "🇯🇵 Biển Chào Tiếng Nhật (Konnichiwa)",
            },
            "japanese_menu": {
                "text": "特製 とんこつラーメン 850円 (おすすめ)",
                "label": "🇯🇵 Thực Đơn Quán Mì Ramen Nhật Bản",
            },
            "japanese_sign": {
                "text": "いらっしゃいませ！ごゆっくりお過ごしください",
                "label": "🇯🇵 Biển Hiệu Cửa Hàng Nhật Bản",
            },
            "airport_exit": {
                "text": "Way Out / Exit / 非常口 / 避難経路",
                "label": "✈️ Biển Chỉ Dẫn Lối Thoát Sân Bay Quốc Tế",
            },
            "french_menu": {
                "text": "Menu du Jour: Soupe à l'oignon & Filet de boeuf",
                "label": "🇫🇷 Thực Đơn Nhà Hàng Pháp",
            },
            "korean_sign": {
                "text": "안녕하세요! 맛있는 불고기 식당",
                "label": "🇰🇷 Biển Hiệu Nhà Hàng Hàn Quốc",
            },
        }

        if sample_type and sample_type in sample_db:
            extracted_text = sample_db[sample_type]["text"]
            context_label = sample_db[sample_type]["label"]
        elif image_base64:
            img_bytes = self._prepare_image_bytes(image_base64)

            # Tier 1: OpenAI Vision if key is configured
            openai_key = os.getenv("OPENAI_API_KEY", "").strip()
            if openai_key:
                try:
                    from openai import OpenAI

                    b64_clean = base64.b64encode(img_bytes).decode("ascii")
                    client_kw: Dict[str, Any] = {"api_key": openai_key, "timeout": 15.0}
                    if os.getenv("OPENAI_BASE_URL", "").strip():
                        client_kw["base_url"] = os.getenv("OPENAI_BASE_URL").strip()
                    client = OpenAI(**client_kw)
                    vision_resp = client.chat.completions.create(
                        model=os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini"),
                        temperature=0.0,
                        response_format={"type": "json_object"},
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text",
                                        "text": (
                                            f"Read ALL visible text in this travel photo accurately (menu, sign, label). "
                                            f"Translate naturally to language code '{target_lang}' and provide pronunciation phonetic. "
                                            f"Return JSON: {{\"extracted_text\": str, \"translated_text\": str, \"phonetic\": str, \"detected_lang\": str, \"context_label\": str}}"
                                        ),
                                    },
                                    {
                                        "type": "image_url",
                                        "image_url": {"url": f"data:image/jpeg;base64,{b64_clean}"},
                                    },
                                ],
                            }
                        ],
                    )
                    v_data = json.loads(vision_resp.choices[0].message.content or "{}")
                    if v_data.get("extracted_text"):
                        return {
                            "ocr_success": True,
                            "ocr_engine": "openai_vision",
                            "context_label": v_data.get("context_label", "📷 Ảnh quét AI Vision"),
                            "extracted_text": v_data["extracted_text"],
                            "translated_text": v_data.get("translated_text") or v_data["extracted_text"],
                            "phonetic": v_data.get("phonetic") or v_data.get("translated_text", ""),
                            "audio_url": self._build_backend_tts_url(
                                v_data.get("translated_text") or v_data["extracted_text"], target_lang
                            ),
                            "source_lang": v_data.get("detected_lang", source_lang),
                            "target_lang": target_lang,
                        }
                except Exception:
                    pass

            # Tier 2: Cloud OCR.space Engine 2 first when source_lang is specified or auto (supports Engine 2 auto & multi-script)
            # AND Local RapidOCR (runs offline & fast)
            rapid_lines: List[str] = []
            ocr_engine = self._get_rapidocr()
            if ocr_engine is not None:
                try:
                    import numpy as np
                    from PIL import Image

                    pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                    arr = np.array(pil_img)
                    result, _ = ocr_engine(arr)
                    if result:
                        # Filter low confidence (< 0.45) to avoid gibberish OCR artifacts
                        for item in result:
                            text_piece = item[1] if len(item) > 1 else ""
                            conf = float(item[2]) if len(item) > 2 else 0.8
                            if text_piece and conf >= 0.45:
                                rapid_lines.append(text_piece)
                except Exception:
                    pass

            rapid_cleaned = self._clean_ocr_text("\n".join(rapid_lines))
            if rapid_cleaned:
                extracted_text = rapid_cleaned
                ocr_engine_used = "rapidocr_local"
                context_label = "📷 Văn bản nhận diện từ ảnh (RapidOCR)"

            # Tier 3: OCR.Space Engine 2 if RapidOCR found nothing or source_lang is non-Latin/CJK/Vietnamese where Engine 2 excels
            if not extracted_text or source_lang in ["ja", "ko", "vi", "th", "ar", "ru"]:
                try:
                    b64_jpg = base64.b64encode(img_bytes).decode("ascii")
                    ocr_lang = OCR_SPACE_LANG_MAP.get(source_lang.lower(), "auto")
                    resp = requests.post(
                        "https://api.ocr.space/parse/image",
                        data={
                            "base64Image": f"data:image/jpeg;base64,{b64_jpg}",
                            "language": ocr_lang,
                            "OCREngine": "2",
                            "scale": "true",
                            "apikey": os.getenv("OCR_SPACE_API_KEY", "helloworld"),
                            "isOverlayRequired": False,
                        },
                        timeout=8,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        parsed_results = data.get("ParsedResults", [])
                        if parsed_results and parsed_results[0].get("ParsedText"):
                            cloud_clean = self._clean_ocr_text(parsed_results[0]["ParsedText"])
                            if cloud_clean:
                                extracted_text = cloud_clean
                                ocr_engine_used = "ocr_space_engine2"
                                context_label = "📷 Văn bản nhận diện từ ảnh (OCR Engine 2)"
                except Exception:
                    pass

            if not extracted_text:
                return {
                    "ocr_success": False,
                    "ocr_engine": "none",
                    "context_label": "⚠️ Không nhận diện được chữ rõ ràng",
                    "extracted_text": "",
                    "translated_text": "Không tìm thấy văn bản rõ nét trong ảnh. Vui lòng chụp gần hơn, đủ sáng hoặc chọn đúng ngôn ngữ nguồn của biển hiệu.",
                    "phonetic": "",
                    "audio_url": "",
                    "source_lang": source_lang,
                    "target_lang": target_lang,
                }

        trans_res = self.translate(extracted_text, target_lang=target_lang, source_lang=source_lang)
        return {
            "ocr_success": True,
            "ocr_engine": ocr_engine_used,
            "context_label": context_label,
            "extracted_text": extracted_text,
            "translated_text": trans_res.get("translated_text", extracted_text),
            "phonetic": trans_res.get("phonetic", ""),
            "audio_url": trans_res.get("audio_url", ""),
            "source_lang": trans_res.get("detected_lang", source_lang),
            "target_lang": target_lang,
        }

    def get_supported_languages(self) -> List[Dict[str, str]]:
        return [
            {
                "code": code,
                "name": info["name"],
                "name_vi": info["name_vi"],
                "native": info["native"],
                "flag": info["flag"],
            }
            for code, info in SUPPORTED_LANGUAGES.items()
        ]


translation_service = TranslationService()
