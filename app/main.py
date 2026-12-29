from fastapi import FastAPI

from app.api.routes import router
from config.settings import settings
from database.connection import init_db

init_db()

app = FastAPI(
    title=settings.APP_NAME,
    description="Hệ thống AI hỗ trợ lập kế hoạch du lịch thông minh",
    version=settings.APP_VERSION,
)

app.include_router(
    router,
    prefix=settings.API_PREFIX,
)