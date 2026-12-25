from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "NexusAI"
    environment: str = "development"
    debug: bool = False
    database_url: str = "sqlite:///./nexus.db"
    groq_api_key: str = "dummy-groq-key"
    groq_model: str = "llama-3.3-70b-versatile"

    model_config = SettingsConfigDict(env_prefix="NEXUSAI_", extra="ignore")

settings = Settings()
