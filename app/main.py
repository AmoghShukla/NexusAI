from fastapi import FastAPI

from app.core.config import Settings, settings
from app.modules.health.router import router as health_router
from app.modules.auth.router import router as auth_router
from app.modules.organizations.router import router as organizations_router
from app.modules.ai.router import router as ai_router
from app.modules.documents.router import router as documents_router
from app.modules.agents.router import router as agents_router


def create_app(config: Settings | None = None) -> FastAPI:
    """Build an application using the supplied or environment-backed settings."""
    config = settings if config is None else config
    application = FastAPI(title=config.app_name, version="0.1.0", debug=config.debug)
    application.include_router(health_router)
    application.include_router(auth_router)
    application.include_router(organizations_router)
    application.include_router(ai_router)
    application.include_router(documents_router)
    application.include_router(agents_router)
    return application


app = create_app()
