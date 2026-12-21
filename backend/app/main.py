import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.db.session import dispose_engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    logger.info("repopilot_starting env=%s", settings.env)
    yield
    await dispose_engine()
    logger.info("repopilot_stopped")


def create_app() -> FastAPI:
    app = FastAPI(
        title="RepoPilot API",
        version="0.1.0",
        lifespan=lifespan,
    )

    allow_origins = ["*"] if settings.cors_origins == ["*"] else settings.cors_origins
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_origins != ["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)
    register_exception_handlers(app)
    return app


app = create_app()
