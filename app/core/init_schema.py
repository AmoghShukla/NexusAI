"""Create missing NexusAI tables. Run with python -m app.core.init_schema."""

from app.core.config import settings
from app.core.database import Database
import app.main  # noqa: F401
from app.modules.auth.models import Base


def main() -> None:
    # Importing the API registers all SQLAlchemy models with the shared metadata.
    database = Database(settings.database_url)
    try:
        Base.metadata.create_all(database.engine)
    finally:
        database.dispose()


if __name__ == "__main__":
    main()
