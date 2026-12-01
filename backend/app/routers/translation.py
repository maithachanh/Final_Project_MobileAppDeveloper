"""
Translation, OCR, and Neural Text-To-Speech API Router.
"""
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, Query, HTTPException, Response
from pydantic import BaseModel, Field

from app.services.translation_service import translation_service
from app.routers.auth import get_current_user_optional

router = APIRouter(prefix="/api/v1/translation", tags=["Translation"])


class TranslationRequest(BaseModel):
    text: str = Field(..., description="Text to translate")
    target_lang: str = Field("en", description="Target ISO language code, e.g. en, vi, ja, fr")
    source_lang: str = Field("auto", description="Source language code or 'auto'")


class OCRTranslateRequest(BaseModel):
    image_base64: Optional[str] = Field(None, description="Base64 encoded image string")
    sample_type: Optional[str] = Field(None, description="Preset tourist sign or menu type")
    target_lang: str = Field("vi", description="Target ISO language code, e.g. vi, en, ja")
    source_lang: str = Field("auto", description="Source language code")


class TTSRequest(BaseModel):
    text: str = Field(..., description="Text to synthesize into MP3 speech")
    lang: str = Field("vi", description="Language code, e.g. vi, ja, en, fr, ko, zh")


@router.post("/translate")
def translate_text(
    req: TranslationRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Translate text between supported Google Translate languages with phonetics and TTS URL."""
    result = translation_service.translate(
        text=req.text,
        target_lang=req.target_lang,
        source_lang=req.source_lang,
    )
    result["user_id"] = current_user.get("id")
    return result


@router.post("/ocr-translate")
def translate_ocr(
    req: OCRTranslateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    """Recognize text from Camera/Gallery image and translate with phonetics and TTS URL."""
    result = translation_service.translate_image_ocr(
        image_base64=req.image_base64,
        sample_type=req.sample_type,
        target_lang=req.target_lang,
        source_lang=req.source_lang,
    )
    result["user_id"] = current_user.get("id")
    return result


@router.get("/tts")
async def synthesize_tts_get(
    text: str = Query(..., min_length=1, max_length=500),
    lang: str = Query("vi"),
) -> Response:
    """Synthesize MP3 neural speech audio via edge-tts / gTTS."""
    try:
        audio_bytes = await translation_service.synthesize_tts_audio(text=text, lang=lang)
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"TTS unavailable: {exc}")


@router.post("/tts")
async def synthesize_tts_post(req: TTSRequest) -> Response:
    """Synthesize MP3 neural speech audio via POST body (handles long multi-paragraph text)."""
    try:
        audio_bytes = await translation_service.synthesize_tts_audio(text=req.text, lang=req.lang)
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"TTS unavailable: {exc}")


@router.get("/languages")
def get_supported_languages(
    current_user: Dict[str, Any] = Depends(get_current_user_optional),
) -> Dict[str, Any]:
    langs = translation_service.get_supported_languages()
    return {"languages": langs, "user_id": current_user.get("id")}
