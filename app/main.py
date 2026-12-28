from fastapi import FastAPI

from config.settings import settings
from app.api.routes import router


app = FastAPI(
    title=settings.APP_NAME,
    description="Hệ thống AI hỗ trợ lập kế hoạch du lịch thông minh",
    version=settings.APP_VERSION
)

app.include_router(
    router,
    prefix=settings.API_PREFIX
)