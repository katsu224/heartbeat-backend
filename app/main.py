import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import auth, button, trigger, websocket, files

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la DB al arrancar."""
    logger.info("🚀 Iniciando Heartbeat Backend...")
    await init_db()
    logger.info("✅ Base de datos lista")
    yield
    logger.info("🛑 Cerrando Heartbeat Backend...")


app = FastAPI(
    title="Heartbeat API",
    description="Backend para la app de parejas Heartbeat 💞",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(button.router, prefix="/api/v1")
app.include_router(trigger.router, prefix="/api/v1")
app.include_router(files.router, prefix="/api/v1")
app.include_router(websocket.router)  # /ws/{user_id} sin prefijo /api


@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "heartbeat"}
