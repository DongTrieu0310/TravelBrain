
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    APP_NAME: str = "TravelBrain - Trợ lý du lịch AI"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    #LMM
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    #External APIs
    TAVILY_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    AVIATIONSTACK_API_KEY: str = ""

    #Database
    DATABASE_URL: str = "sqlite:///./travelbrain.db"

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()