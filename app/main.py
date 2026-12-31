from fastapi import FastAPI
from app.modules.health.router import router as health_router
from app.modules.auth.router import router as auth_router
from app.modules.organizations.router import router as organizations_router
from app.modules.ai.router import router as ai_router
from app.modules.documents.router import router as documents_router
from app.modules.agents.router import router as agents_router
from app.modules.metrics.router import router as metrics_router
from app.modules.workflows.router import router as workflows_router
from app.modules.dashboard.router import router as dashboard_router

app = FastAPI(title="NexusAI", version="0.1.0")

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(organizations_router)
app.include_router(ai_router)
app.include_router(documents_router)
app.include_router(agents_router)
app.include_router(metrics_router)
app.include_router(workflows_router)
app.include_router(dashboard_router)
