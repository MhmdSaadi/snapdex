from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..repositories import shots as shot_repo

router = APIRouter()


@router.get("/image/{key}")
def image(key: str) -> FileResponse:
    path = shot_repo.get_shot_path(key)
    if not path or not Path(path).exists():
        raise HTTPException(404)
    return FileResponse(path)
