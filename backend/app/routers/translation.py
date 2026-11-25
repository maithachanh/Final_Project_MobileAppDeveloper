"""
Translation API Router powered by Google Translate engine.
"""
from fastapi import APIRouter, Body, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, List
from app.services.translation_service import translation_service
from app.routers.auth import get_current_user_optional

router = APIRouter(prefix="/api/v1/translation", tags=["Translation"])

class TranslationRequest(BaseModel):
    text: str = Field(..., description="Text to translate")
    target_lang: str = Field("en", description="Target ISO language code, e.g. en, vi, ja, fr")
    source_lang: str = Field("auto", description="Source language code or 'auto'")

@router.post("/translate")
def translate_text(req: TranslationRequest, current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Translate text between any of the 130+ supported Google Translate languages."""
    result = translation_service.translate(
        text=req.text,
        target_lang=req.target_lang,
        source_lang=req.source_lang
    )
    result["user_id"] = current_user.get("id", 1)
    return result

@router.get("/languages")
def get_supported_languages(current_user: Dict[str, Any] = Depends(get_current_user_optional)) -> Dict[str, Any]:
    """Retrieve full catalog of supported languages."""
    langs = translation_service.get_supported_languages()
    return {"languages": langs, "user_id": current_user.get("id", 1)}
