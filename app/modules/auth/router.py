from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import Database
from app.core.config import settings
from app.modules.auth.schema import UserCreate, UserResponse, TokenResponse
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

def get_db() -> Session:
    db = Database(settings.database_url if hasattr(settings, "database_url") else "sqlite:///./nexus.db")
    with db.session() as session:
        yield session

def get_auth_service(session: Session = Depends(get_db)) -> AuthService:
    return AuthService(session)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, service: AuthService = Depends(get_auth_service)) -> UserResponse:
    return service.register_user(user_in)

@router.post("/token", response_model=TokenResponse)
async def login(user_in: UserCreate, service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    return service.authenticate_user(user_in)
