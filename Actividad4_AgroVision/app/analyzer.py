from __future__ import annotations

from io import BytesIO
from math import sqrt
from typing import Callable, Iterable

from PIL import Image, ImageStat

from app.domain import AnalysisResult, AnalysisStatus, Crop


class ImageAnalyzer:
    """Analiza una imagen y produce un resultado preventivo para el prototipo.

    La clase encapsula el procesamiento visual y mantiene separada esta
    responsabilidad de la API y de la persistencia.
    """

    MIN_IMAGE_SIZE = 40
    SAMPLE_SIZE = (240, 240)

    def analyze(self, raw: bytes, crop: Crop) -> AnalysisResult:
        image = self._open_image(raw)
        sample = self._prepare_sample(image)
        pixels = list(sample.get_flattened_data())

        metrics = self._calculate_metrics(pixels, sample)
        health_score = self._calculate_health_score(metrics)
        symptoms = self._detect_symptoms(metrics)
        status, label, recommendation = self._classify(health_score)
        confidence = self._estimate_confidence(health_score, metrics["variability"])

        return AnalysisResult(
            label=label,
            status=status,
            confidence=round(confidence * 100, 1),
            health_score=round(health_score, 1),
            green_ratio=round(metrics["green_ratio"] * 100, 1),
            yellow_ratio=round(metrics["yellow_ratio"] * 100, 1),
            brown_ratio=round(metrics["brown_ratio"] * 100, 1),
            dark_ratio=round(metrics["dark_ratio"] * 100, 1),
            brightness=round(metrics["brightness"], 1),
            symptoms=symptoms,
            recommendation=recommendation,
        )

    def _open_image(self, raw: bytes) -> Image.Image:
        try:
            image = Image.open(BytesIO(raw)).convert("RGB")
        except Exception as exc:
            raise ValueError("El archivo no es una imagen válida") from exc
        if image.width < self.MIN_IMAGE_SIZE or image.height < self.MIN_IMAGE_SIZE:
            raise ValueError("La imagen debe tener al menos 40x40 píxeles")
        return image

    def _prepare_sample(self, image: Image.Image) -> Image.Image:
        sample = image.copy()
        sample.thumbnail(self.SAMPLE_SIZE)
        return sample

    def _calculate_metrics(self, pixels: Iterable[tuple[int, int, int]], sample: Image.Image) -> dict:
        pixels = list(pixels)
        green_ratio = self._ratio(pixels, lambda r, g, b: g > r * 1.10 and g > b * 1.10 and g > 65)
        yellow_ratio = self._ratio(pixels, lambda r, g, b: r > 120 and g > 105 and b < 105 and abs(r - g) < 85)
        brown_ratio = self._ratio(pixels, lambda r, g, b: r > 65 and 0.35 < (g / max(r, 1)) < 0.85 and b < g * 0.85)
        dark_ratio = self._ratio(pixels, lambda r, g, b: (r + g + b) / 3 < 55)
        stat = ImageStat.Stat(sample)
        brightness = sum(stat.mean) / 3
        variability = sum(sqrt(v) for v in stat.var) / 3
        return {
            "green_ratio": green_ratio,
            "yellow_ratio": yellow_ratio,
            "brown_ratio": brown_ratio,
            "dark_ratio": dark_ratio,
            "brightness": brightness,
            "variability": variability,
        }

    def _calculate_health_score(self, metrics: dict) -> float:
        stress = (
            metrics["yellow_ratio"] * 0.34
            + metrics["brown_ratio"] * 0.42
            + metrics["dark_ratio"] * 0.18
            + max(0.0, (65 - metrics["brightness"]) / 255) * 0.18
            + max(0.0, (18 - metrics["variability"]) / 100) * 0.08
        )
        benefit = metrics["green_ratio"] * 0.48
        return max(0.0, min(100.0, 72 + benefit * 42 - stress * 120))

    def _detect_symptoms(self, metrics: dict) -> list[str]:
        symptoms: list[str] = []
        if metrics["yellow_ratio"] >= 0.12:
            symptoms.append("amarillamiento visible")
        if metrics["brown_ratio"] >= 0.08:
            symptoms.append("zonas marrones o necróticas")
        if metrics["dark_ratio"] >= 0.12:
            symptoms.append("manchas oscuras relevantes")
        if metrics["green_ratio"] < 0.22:
            symptoms.append("baja predominancia de tejido verde")
        if metrics["brightness"] < 62:
            symptoms.append("imagen muy oscura; se recomienda repetir la captura")
        return symptoms or ["no se detectaron patrones visuales fuertes de estrés"]

    def _classify(self, health_score: float) -> tuple[AnalysisStatus, str, str]:
        if health_score >= 72:
            return (
                AnalysisStatus.HEALTHY,
                "Apariencia saludable",
                "Mantener el monitoreo preventivo. Si existen síntomas no visibles en la fotografía, consultar a un profesional agronómico.",
            )
        if health_score >= 48:
            return (
                AnalysisStatus.OBSERVATION,
                "Requiere observación",
                "Tomar una nueva fotografía con buena iluminación y revisar el cultivo en campo. Si los síntomas persisten, solicitar concepto técnico.",
            )
        return (
            AnalysisStatus.POSSIBLE_AFFECTATION,
            "Posible afectación visual",
            "Aislar visualmente la zona afectada, registrar nuevas fotografías y solicitar revisión de un técnico o ingeniero agrónomo antes de aplicar tratamientos.",
        )

    @staticmethod
    def _estimate_confidence(health_score: float, variability: float) -> float:
        return min(0.94, max(0.55, 0.60 + abs(health_score - 60) / 180 + min(0.12, variability / 600)))

    @staticmethod
    def _ratio(pixels: list[tuple[int, int, int]], predicate: Callable[[int, int, int], bool]) -> float:
        if not pixels:
            return 0.0
        return sum(1 for p in pixels if predicate(*p)) / len(pixels)
