import logging
import os
import app.common.database.models
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from logging.handlers import RotatingFileHandler

from app.config import settings
from app.messaging.redis_bus import RedisListener


logger = logging.getLogger("aurora")
_listener = RedisListener()


def _configure_logging() -> None:
    os.makedirs(settings.LOG_DIR, exist_ok=True)
    log_path = os.path.join(settings.LOG_DIR, settings.LOG_FILE)

    logger.setLevel(logging.INFO)
    if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3)
        fmt = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        handler.setFormatter(fmt)
        handler.setLevel(logging.INFO)
        logger.addHandler(handler)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    _configure_logging()
    logger.info("Starting FastAPI application...")
    if settings.TESTING:
        logger.info("TESTING mode is ON")

    # Start background Redis listener
    _listener.start()

    try:
        yield
    finally:
        # Shutdown
        _listener.stop()
        logger.info("FastAPI application shutting down.")


app = FastAPI(lifespan=lifespan)

# Historical permissive CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


@app.get("/")
def hello():
    return "Hello World!"


@app.get("/ping")
def ping():
    return {"status": "ok"}
