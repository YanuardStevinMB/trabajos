from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.services import AnalysisService

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

repository = SQLiteAnalysisRepository()
service = AnalysisService(ImageAnalyzer(), repository)


@asynccontextmanager
async def lifespan(app: FastAPI):
    repository.initialize()
    yield


app = FastAPI(
    title="AgroVision API",
    version="2.0.0",
    description="Aplicación final orientada a objetos para detección temprana de posibles afectaciones visuales en cultivos.",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "agrovision", "version": "2.0.0"}


@app.get("/api/crops")
def crops() -> list[dict]:
    return service.supported_crops()


@app.get("/api/stats")
def analysis_stats() -> dict:
    return service.stats()


@app.get("/api/analyses")
def analyses(limit: int = 20) -> list[dict]:
    return service.list_analyses(limit)


@app.get("/api/analyses/{analysis_id}")
def analysis_detail(analysis_id: int) -> dict:
    data = service.get_analysis(analysis_id)
    if not data:
        raise HTTPException(status_code=404, detail="Análisis no encontrado")
    return data


@app.post("/api/analyses", status_code=201)
async def create_analysis(crop: str = Form(...), image: UploadFile = File(...)) -> dict:
    raw = await image.read(AnalysisService.MAX_IMAGE_BYTES + 1)
    try:
        return service.create_analysis(
            crop_code=crop,
            filename=image.filename or "imagen",
            content_type=image.content_type or "application/octet-stream",
            raw=raw,
        )
    except ValueError as exc:
        detail = str(exc)
        if "Formato" in detail:
            raise HTTPException(status_code=415, detail=detail) from exc
        if "tamaño máximo" in detail:
            raise HTTPException(status_code=413, detail=detail) from exc
        raise HTTPException(status_code=422, detail=detail) from exc
