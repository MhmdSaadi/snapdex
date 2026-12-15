from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from .core import config, db
from .core.tasks import start
from .routes import routers
from .services import scanner


@asynccontextmanager
async def lifespan(_):
    db.init()
    start(scanner.scheduler())
    yield


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        if origin not in (None, *config.allowed_origins()):
            return PlainTextResponse("Blocked", 403)
    return await call_next(request)


for router in routers:
    app.include_router(router)
