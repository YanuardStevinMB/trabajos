from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum


class Crop(str, Enum):
    CAFE = "cafe"
    YUCA = "yuca"
    BANANO = "banano"
    PLATANO = "platano"
    AGUACATE = "aguacate"

    @property
    def display_name(self) -> str:
        return {
            Crop.CAFE: "Café",
            Crop.YUCA: "Yuca",
            Crop.BANANO: "Banano",
            Crop.PLATANO: "Plátano",
            Crop.AGUACATE: "Aguacate",
        }[self]


class AnalysisStatus(str, Enum):
    HEALTHY = "SALUDABLE"
    OBSERVATION = "OBSERVACION"
    POSSIBLE_AFFECTATION = "POSIBLE_AFECTACION"


@dataclass(frozen=True)
class AnalysisResult:
    label: str
    status: AnalysisStatus
    confidence: float
    health_score: float
    green_ratio: float
    yellow_ratio: float
    brown_ratio: float
    dark_ratio: float
    brightness: float
    symptoms: list[str]
    recommendation: str

    def to_dict(self) -> dict:
        data = asdict(self)
        data["status"] = self.status.value
        return data


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str
    created_at: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Plot:
    id: int
    user_id: int
    name: str
    crop: Crop
    location: str
    created_at: str

    def to_dict(self) -> dict:
        data = asdict(self)
        data["crop"] = self.crop.value
        return data
