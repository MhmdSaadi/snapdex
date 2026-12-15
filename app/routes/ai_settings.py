from fastapi import APIRouter, HTTPException

from ..schemas.ai_settings import AISettingsIn, AISettingsOut
from ..services import ai_settings

router = APIRouter()


@router.get("/api/settings/ai", response_model=AISettingsOut)
def get_ai_settings() -> AISettingsOut:
    return ai_settings.get_public_ai_settings()


@router.put("/api/settings/ai", response_model=AISettingsOut)
def update_ai_settings(payload: AISettingsIn) -> AISettingsOut:
    try:
        return ai_settings.save_ai_settings(payload)
    except ValueError as error:
        raise HTTPException(400, str(error))
