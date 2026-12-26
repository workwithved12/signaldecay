from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import logger
from app.database.session import Base, engine, SessionLocal
from app.api.routes import router as api_router
from app.services.seed import seed_database

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s (%s)", settings.APP_NAME, settings.APP_VERSION, settings.ENVIRONMENT)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        res = seed_database(db)
        logger.info("Database initialization: %s", res)
    finally:
        db.close()
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


app = FastAPI(
    title="SignalDecay API",
    description="Global Socioeconomic Early Warning Intelligence Platform API",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/")
def root():
    return {
        "name": "SignalDecay",
        "tagline": "Global Socioeconomic Early Warning Intelligence",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
