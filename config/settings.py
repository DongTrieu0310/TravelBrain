from pydantic_settings import BaseSettings,SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "TravelBrain - Trợ lý du lịch AI"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    #LMM
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    #External APIs
    TAVILY_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    AVIATIONSTACK_API_KEY: str = ""

    #Database
    DATABASE_URL: str = "sqlite:///./travelbrain.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()