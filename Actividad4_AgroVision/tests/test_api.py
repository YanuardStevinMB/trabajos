from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.main import app
from app.services import AnalysisService, AuthService, PlotService
import app.main as main_module


def png_bytes(color=(65, 145, 70)):
    image = Image.new("RGB", (120, 120), color)
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def configure_test_services(tmp_path: Path):
    repository = SQLiteAnalysisRepository(tmp_path / "test.db")
    repository.initialize()
    main_module.repository = repository
    main_module.analysis_service = AnalysisService(ImageAnalyzer(), repository)
    main_module.auth_service = AuthService(repository)
    main_module.plot_service = PlotService(repository)


def register(client: TestClient, email="usuario@example.com"):
    response = client.post(
        "/api/auth/register",
        json={"name": "Usuario Prueba", "email": email, "password": "clave123"},
    )
    assert response.status_code == 200
    return response.json()


def test_requires_session_for_private_endpoints(tmp_path: Path):
    configure_test_services(tmp_path)
    client = TestClient(app)
    assert client.get("/api/stats").status_code == 401
    assert client.get("/api/analyses").status_code == 401


def test_register_login_and_profile(tmp_path: Path):
    configure_test_services(tmp_path)
    client = TestClient(app)
    user = register(client)
    assert user["email"] == "usuario@example.com"
    assert client.get("/api/auth/me").json()["name"] == "Usuario Prueba"
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401
    login = client.post(
        "/api/auth/login",
        json={"email": "usuario@example.com", "password": "clave123"},
    )
    assert login.status_code == 200


def test_plot_analysis_dashboard_and_history_flow(tmp_path: Path):
    configure_test_services(tmp_path)
    client = TestClient(app)
    register(client)

    plot = client.post(
        "/api/plots",
        json={"name": "Lote Norte", "crop": "cafe", "location": "Neiva"},
    )
    assert plot.status_code == 201
    plot_id = plot.json()["id"]

    response = client.post(
        "/api/analyses",
        data={"crop": "cafe", "plot_id": str(plot_id)},
        files={"image": ("hoja.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["crop"] == "cafe"
    assert payload["plot_name"] == "Lote Norte"

    stats = client.get("/api/stats").json()
    assert stats["total"] == 1
    assert stats["healthy_pct"] + stats["observation_pct"] + stats["affected_pct"] == 100.0
    assert stats["avg_score"] > 0
    assert stats["crop_counts"][0]["crop"] == "cafe"

    history = client.get("/api/analyses?crop=cafe").json()
    assert len(history) == 1
    assert history[0]["id"] == payload["id"]

    plots = client.get("/api/plots").json()
    assert plots[0]["analysis_count"] == 1


def test_history_is_isolated_by_user(tmp_path: Path):
    configure_test_services(tmp_path)
    first = TestClient(app)
    register(first, "uno@example.com")
    first.post(
        "/api/analyses",
        data={"crop": "cafe"},
        files={"image": ("uno.png", png_bytes(), "image/png")},
    )
    second = TestClient(app)
    register(second, "dos@example.com")
    assert second.get("/api/analyses").json() == []
    assert second.get("/api/stats").json()["total"] == 0


def test_rejects_invalid_content_type(tmp_path: Path):
    configure_test_services(tmp_path)
    client = TestClient(app)
    register(client)
    response = client.post(
        "/api/analyses",
        data={"crop": "cafe"},
        files={"image": ("archivo.txt", b"hola", "text/plain")},
    )
    assert response.status_code == 415


def test_rejects_invalid_crop(tmp_path: Path):
    configure_test_services(tmp_path)
    client = TestClient(app)
    register(client)
    response = client.post(
        "/api/analyses",
        data={"crop": "maiz"},
        files={"image": ("hoja.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 422
