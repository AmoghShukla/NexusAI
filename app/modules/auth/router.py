import jwt
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.database import Database
from app.core.config import settings
from app.modules.auth.schema import UserCreate, UserResponse, TokenResponse
from app.modules.auth.models import UserModel
from app.modules.auth.repository import AuthRepository
from app.modules.auth.service import ALGORITHM, AuthService, get_signing_key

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
async def login(
    user_in: UserCreate,
    response: Response,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    token = service.authenticate_user(user_in)
    response.headers["Cache-Control"] = "no-store"
    return token

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_db),
) -> UserModel:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    try:
        claims = jwt.decode(
            credentials.credentials,
            get_signing_key(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError as exc:
        raise unauthorized from exc
    user = AuthRepository(session).get_by_email(claims["sub"])
    if user is None or not user.is_active:
        raise unauthorized
    return user


@router.get("/me", response_model=UserResponse)
def read_current_user(
    response: Response,
    user: UserModel = Depends(get_current_user),
) -> UserResponse:
    response.headers["Cache-Control"] = "no-store"
    return UserResponse.model_validate(user)
