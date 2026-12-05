from io import BytesIO

from PIL import Image, ImageDraw
import pytest

from app.analyzer import ImageAnalyzer
from app.domain import AnalysisStatus, Crop


def image_bytes(color, size=(120, 120)):
    image = Image.new("RGB", size, color)
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def spotted_leaf_bytes():
    image = Image.new("RGB", (180, 180), (55, 145, 70))
    draw = ImageDraw.Draw(image)
    draw.ellipse((45, 30, 100, 85), fill=(125, 72, 35))
    draw.ellipse((95, 90, 155, 150), fill=(105, 55, 28))
    draw.ellipse((25, 110, 70, 155), fill=(135, 82, 42))
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def test_green_image_is_not_flagged_as_severe():
    result = ImageAnalyzer().analyze(image_bytes((55, 150, 70)), Crop.CAFE)
    assert result.status in {AnalysisStatus.HEALTHY, AnalysisStatus.OBSERVATION}
    assert result.green_ratio > 70


def test_brown_image_is_flagged_for_attention():
    result = ImageAnalyzer().analyze(image_bytes((125, 75, 35)), Crop.AGUACATE)
    assert result.status in {
        AnalysisStatus.OBSERVATION,
        AnalysisStatus.POSSIBLE_AFFECTATION,
    }
    assert result.brown_ratio > 70


def test_green_leaf_with_brown_lesions_is_not_classified_as_healthy():
    result = ImageAnalyzer().analyze(spotted_leaf_bytes(), Crop.CAFE)
    assert result.status in {
        AnalysisStatus.OBSERVATION,
        AnalysisStatus.POSSIBLE_AFFECTATION,
    }
    assert result.brown_ratio >= 8


def test_rejects_tiny_image():
    with pytest.raises(ValueError, match="40x40"):
        ImageAnalyzer().analyze(image_bytes((20, 100, 20), (10, 10)), Crop.CAFE)
