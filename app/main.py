from fastapi import FastAPI

from app.core.config import Settings, settings
from app.modules.health.router import router as health_router


def create_app(config: Settings | None = None) -> FastAPI:
    """Build an application using the supplied or environment-backed settings."""
    config = settings if config is None else config
    application = FastAPI(title=config.app_name, version="0.1.0", debug=config.debug)
    application.include_router(health_router)
    return application


app = create_app()
