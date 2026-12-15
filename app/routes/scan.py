import asyncio

from fastapi import APIRouter

from ..core.tasks import start
from ..schemas.scan import ScanOut
from ..services import scanner

router = APIRouter()


@router.post("/api/scan", status_code=202, response_model=ScanOut)
async def scan_now() -> ScanOut:
    if not scanner.lock.locked():
        start(scanner.scan())
        await asyncio.sleep(0.05)
    return ScanOut(scanning=scanner.lock.locked())
