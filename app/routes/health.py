from fastapi import APIRouter

from ..core import db
from ..schemas.health import HealthOut

router = APIRouter()


@router.get("/api/health", response_model=HealthOut)
def health() -> HealthOut:
    db.ping()
    return HealthOut(ok=True)
