from __future__ import annotations

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.domain import Crop


class AnalysisService:
    """Caso de uso principal: validar, analizar y persistir una imagen."""

    ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
    MAX_IMAGE_BYTES = 8 * 1024 * 1024

    def __init__(self, analyzer: ImageAnalyzer, repository: SQLiteAnalysisRepository) -> None:
        self.analyzer = analyzer
        self.repository = repository

    def supported_crops(self) -> list[dict]:
        return [{"code": crop.value, "name": crop.display_name} for crop in Crop]

    def create_analysis(self, crop_code: str, filename: str, content_type: str, raw: bytes) -> dict:
        crop = self._parse_crop(crop_code)
        self._validate_upload(content_type, raw)
        result = self.analyzer.analyze(raw, crop)
        analysis_id = self.repository.save(crop, filename, result)
        saved = self.repository.get(analysis_id)
        if saved is None:
            raise RuntimeError("No fue posible recuperar el análisis guardado")
        return saved

    def get_analysis(self, analysis_id: int) -> dict | None:
        return self.repository.get(analysis_id)

    def list_analyses(self, limit: int = 20) -> list[dict]:
        return self.repository.list(max(1, min(limit, 100)))

    def stats(self) -> dict:
        return self.repository.stats()

    @staticmethod
    def _parse_crop(crop_code: str) -> Crop:
        try:
            return Crop(crop_code)
        except ValueError as exc:
            raise ValueError("Cultivo no soportado") from exc

    def _validate_upload(self, content_type: str, raw: bytes) -> None:
        if content_type not in self.ALLOWED_TYPES:
            raise ValueError("Formato no permitido. Use JPG, PNG o WEBP")
        if len(raw) > self.MAX_IMAGE_BYTES:
            raise ValueError("La imagen supera el tamaño máximo de 8 MB")
