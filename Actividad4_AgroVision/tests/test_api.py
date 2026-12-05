from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.main import app
from app.services import AnalysisService
import app.main as main_module


def png_bytes(color=(65, 145, 70)):
    image = Image.new("RGB", (120, 120), color)
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def configure_test_service(tmp_path: Path):
    repository = SQLiteAnalysisRepository(tmp_path / "test.db")
    repository.initialize()
    main_module.repository = repository
    main_module.service = AnalysisService(ImageAnalyzer(), repository)


def test_health_and_analysis_flow(tmp_path: Path):
    configure_test_service(tmp_path)
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"
    assert any(c["code"] == "cafe" for c in client.get("/api/crops").json())

    response = client.post(
        "/api/analyses",
        data={"crop": "cafe"},
        files={"image": ("hoja.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["crop"] == "cafe"
    assert payload["filename"] == "hoja.png"
    assert {"health_score", "confidence", "symptoms", "recommendation"} <= payload.keys()

    history = client.get("/api/analyses").json()
    assert len(history) == 1
    assert history[0]["id"] == payload["id"]


def test_rejects_invalid_content_type(tmp_path: Path):
    configure_test_service(tmp_path)
    client = TestClient(app)
    response = client.post(
        "/api/analyses",
        data={"crop": "cafe"},
        files={"image": ("archivo.txt", b"hola", "text/plain")},
    )
    assert response.status_code == 415


def test_rejects_invalid_crop(tmp_path: Path):
    configure_test_service(tmp_path)
    client = TestClient(app)
    response = client.post(
        "/api/analyses",
        data={"crop": "maiz"},
        files={"image": ("hoja.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 422
