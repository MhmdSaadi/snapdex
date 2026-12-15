from .health import router as health_router
from .images import router as images_router
from .overview import router as overview_router
from .scan import router as scan_router
from .settings import router as settings_router
from .topics import router as topics_router

routers = (
    overview_router,
    scan_router,
    settings_router,
    topics_router,
    health_router,
    images_router,
)

__all__ = ["routers"]
