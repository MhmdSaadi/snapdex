from fastapi import APIRouter

from ..repositories import settings as settings_repo
from ..schemas.settings import SettingsIn, SettingsOut

router = APIRouter()


@router.put("/api/settings", response_model=SettingsOut)
def update_settings(payload: SettingsIn) -> SettingsOut:
    settings_repo.update_hours(payload.hours)
    return SettingsOut(hours=payload.hours)
