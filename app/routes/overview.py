from fastapi import APIRouter

from ..schemas.overview import OverviewOut
from ..services import library

router = APIRouter()


@router.get("/api/overview", response_model=OverviewOut)
def get_overview() -> dict:
    return library.overview()
