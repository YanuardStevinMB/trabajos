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


def test_repository_persists_and_reports_stats(tmp_path: Path):
    repo = SQLiteAnalysisRepository(tmp_path / "repository.db")
    repo.initialize()
    new_id = repo.save(Crop.CAFE, "hoja.png", result())
    saved = repo.get(new_id)
    assert saved is not None
    assert saved["status"] == "SALUDABLE"
    assert repo.stats() == {"total": 1, "healthy": 1, "observation": 0, "affected": 0}
