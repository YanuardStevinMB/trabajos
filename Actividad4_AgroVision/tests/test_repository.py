from pathlib import Path

from app.database import SQLiteAnalysisRepository
from app.domain import AnalysisResult, AnalysisStatus, Crop


def result() -> AnalysisResult:
    return AnalysisResult(
        label="Apariencia saludable",
        status=AnalysisStatus.HEALTHY,
        confidence=80.0,
        health_score=88.0,
        green_ratio=75.0,
        yellow_ratio=3.0,
        brown_ratio=2.0,
        dark_ratio=1.0,
        brightness=120.0,
        symptoms=["sin patrones fuertes"],
        recommendation="Mantener monitoreo.",
    )


def create_user(repo: SQLiteAnalysisRepository) -> int:
    user = repo.create_user("Usuario", "repo@example.com", "hash", "salt")
    return user.id


def test_repository_persists_and_reports_stats(tmp_path: Path):
    repo = SQLiteAnalysisRepository(tmp_path / "repository.db")
    repo.initialize()
    user_id = create_user(repo)
    plot = repo.create_plot(user_id, "Lote 1", Crop.CAFE, "Neiva")
    new_id = repo.save(user_id, Crop.CAFE, "hoja.png", result(), plot.id)
    saved = repo.get(user_id, new_id)
    assert saved is not None
    assert saved["status"] == "SALUDABLE"
    assert saved["plot_name"] == "Lote 1"

    stats = repo.stats(user_id)
    assert stats["total"] == 1
    assert stats["healthy"] == 1
    assert stats["healthy_pct"] == 100.0
    assert stats["avg_score"] == 88.0

    plots = repo.list_plots(user_id)
    assert plots[0]["analysis_count"] == 1
    assert plots[0]["avg_score"] == 88.0
