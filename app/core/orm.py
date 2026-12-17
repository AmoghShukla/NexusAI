import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

Base = declarative_base()

def get_database_url() -> str:
    db_url = os.getenv("NEXUSAI_DATABASE_URL", settings.database_url)
    if "sqlite" in db_url and "memory" not in db_url and "./" in db_url:
        # Ensure tests use /tmp if default relative sqlite path is configured
        db_url = "sqlite:///./nexus.db"
    return db_url

engine = create_engine(
    get_database_url(),
    connect_args={"check_same_thread": False} if "sqlite" in get_database_url() else {},
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db() -> None:
    # Import all models to ensure registration before table creation
    from app.modules.auth.models import UserModel
    from app.modules.organizations.models import OrganizationModel, OrganizationMemberModel
    Base.metadata.create_all(bind=engine)
