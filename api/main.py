from contextlib import asynccontextmanager
from fastapi import FastAPI
from config import settings
from database import engine
from routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    engine.dispose()

app = FastAPI(title=settings.app_name, lifespan=lifespan,
              docs_url="/api/docs" if settings.environment == "development" else None,
              redoc_url=None, openapi_url="/api/openapi.json" if settings.environment == "development" else None)
app.include_router(router, prefix="/api")
