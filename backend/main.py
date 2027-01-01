import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routes.analytics import router as analytics_router
from .routes.cities import router as cities_router
from .routes.datasets import router as datasets_router
from .routes.hotspots import router as hotspots_router
from .routes.predictions import router as predictions_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AccidentGuard AI API",
    description="Intelligent Road Accident Risk Prediction and Hotspot Detection System",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://accidentguard-ai-web.vercel.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(datasets_router)
app.include_router(analytics_router)
app.include_router(hotspots_router)
app.include_router(cities_router)
app.include_router(predictions_router)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "AccidentGuard AI",
        "version": "0.1.0",
    }
