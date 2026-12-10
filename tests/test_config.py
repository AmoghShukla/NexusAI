import os
from app.core.config import Settings

def test_settings_defaults():
    settings = Settings(_env_file=None)
    assert settings.app_name == "NexusAI"
    assert settings.environment == "development"
    assert settings.debug is False

def test_settings_env_override(monkeypatch):
    monkeypatch.setenv("NEXUSAI_APP_NAME", "NexusAI-Test")
    monkeypatch.setenv("NEXUSAI_DEBUG", "true")
    settings = Settings(_env_file=None)
    assert settings.app_name == "NexusAI-Test"
    assert settings.debug is True
