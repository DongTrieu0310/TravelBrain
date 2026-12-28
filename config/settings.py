from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "TravelBrain - Trợ lý du lịch AI"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"


settings = Settings()