from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.domain import User
from app.services import AnalysisService, AuthService, PlotService

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SESSION_COOKIE = "agrovision_session"

repository = SQLiteAnalysisRepository()
analysis_service = AnalysisService(ImageAnalyzer(), repository)
auth_service = AuthService(repository)
plot_service = PlotService(repository)


class RegisterInput(BaseModel):
    name: str
    email: str
    password: str


class LoginInput(BaseModel):
    email: str
    password: str


class PlotInput(BaseModel):
    name: str
    crop: str
    location: str = ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    repository.initialize()
    yield


app = FastAPI(
    title="AgroVision API",
    version="3.1.0",
    description="Aplicación orientada a objetos con autenticación, lotes, dashboard, análisis e historial.",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def require_user(request: Request) -> User:
    user = auth_service.current_user(request.cookies.get(SESSION_COOKIE))
    if user is None:
        raise HTTPException(status_code=401, detail="Debes iniciar sesión")
    return user


def session_response(user: User, token: str) -> JSONResponse:
    response = JSONResponse(user.to_dict())
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=AuthService.SESSION_SECONDS,
        httponly=True,
        samesite="lax",
        secure=False,
    )
    return response


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "agrovision", "version": "3.1.0"}


@app.post("/api/auth/register")
def register(payload: RegisterInput) -> JSONResponse:
    try:
        user, token = auth_service.register(payload.name, payload.email, payload.password)
        return session_response(user, token)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/auth/login")
def login(payload: LoginInput) -> JSONResponse:
    try:
        user, token = auth_service.login(payload.email, payload.password)
        return session_response(user, token)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.post("/api/auth/logout")
def logout(request: Request) -> JSONResponse:
    auth_service.logout(request.cookies.get(SESSION_COOKIE))
    response = JSONResponse({"ok": True})
    response.delete_cookie(SESSION_COOKIE)
    return response


@app.get("/api/auth/me")
def me(user: User = Depends(require_user)) -> dict:
    return user.to_dict()


@app.get("/api/crops")
def crops(user: User = Depends(require_user)) -> list[dict]:
    return analysis_service.supported_crops()


@app.get("/api/stats")
def analysis_stats(user: User = Depends(require_user)) -> dict:
    return analysis_service.stats(user.id)


@app.get("/api/plots")
def plots(user: User = Depends(require_user)) -> list[dict]:
    return plot_service.list(user.id)


@app.post("/api/plots", status_code=201)
def create_plot(payload: PlotInput, user: User = Depends(require_user)) -> dict:
    try:
        return plot_service.create(user.id, payload.name, payload.crop, payload.location)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/analyses")
def analyses(
    limit: int = 20,
    crop: str | None = None,
    status: str | None = None,
    user: User = Depends(require_user),
) -> list[dict]:
    try:
        return analysis_service.list_analyses(user.id, limit, crop, status)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/api/analyses/{analysis_id}")
def analysis_detail(analysis_id: int, user: User = Depends(require_user)) -> dict:
    data = analysis_service.get_analysis(user.id, analysis_id)
    if not data:
        raise HTTPException(status_code=404, detail="Análisis no encontrado")
    return data


@app.post("/api/analyses", status_code=201)
async def create_analysis(
    crop: str = Form(...),
    image: UploadFile = File(...),
    plot_id: int | None = Form(None),
    user: User = Depends(require_user),
) -> dict:
    raw = await image.read(AnalysisService.MAX_IMAGE_BYTES + 1)
    try:
        return analysis_service.create_analysis(
            user_id=user.id,
            crop_code=crop,
            filename=image.filename or "imagen",
            content_type=image.content_type or "application/octet-stream",
            raw=raw,
            plot_id=plot_id,
        )
    except ValueError as exc:
        detail = str(exc)
        if "Formato" in detail:
            raise HTTPException(status_code=415, detail=detail) from exc
        if "tamaño máximo" in detail:
            raise HTTPException(status_code=413, detail=detail) from exc
        raise HTTPException(status_code=422, detail=detail) from exc
