from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import time

from app.analyzer import ImageAnalyzer
from app.database import SQLiteAnalysisRepository
from app.domain import Crop, User


class PasswordHasher:
    ITERATIONS = 180_000

    @classmethod
    def hash_password(cls, password: str, salt: bytes | None = None) -> tuple[str, str]:
        salt = salt or secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, cls.ITERATIONS)
        return base64.b64encode(digest).decode(), base64.b64encode(salt).decode()

    @classmethod
    def verify(cls, password: str, expected_hash: str, salt_b64: str) -> bool:
        salt = base64.b64decode(salt_b64.encode())
        digest, _ = cls.hash_password(password, salt)
        return hmac.compare_digest(digest, expected_hash)


class AuthService:
    SESSION_SECONDS = 60 * 60 * 24 * 7

    def __init__(self, repository: SQLiteAnalysisRepository) -> None:
        self.repository = repository

    def register(self, name: str, email: str, password: str) -> tuple[User, str]:
        name = name.strip()
        email = email.strip().lower()
        if len(name) < 2:
            raise ValueError("Ingresa un nombre válido")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Ingresa un correo válido")
        if len(password) < 6:
            raise ValueError("La contraseña debe tener mínimo 6 caracteres")
        if self.repository.get_user_auth_by_email(email):
            raise ValueError("Ya existe una cuenta con este correo")
        password_hash, salt = PasswordHasher.hash_password(password)
        user = self.repository.create_user(name, email, password_hash, salt)
        return user, self._new_session(user.id)

    def login(self, email: str, password: str) -> tuple[User, str]:
        auth = self.repository.get_user_auth_by_email(email)
        if not auth or not PasswordHasher.verify(password, auth["password_hash"], auth["salt"]):
            raise ValueError("Correo o contraseña incorrectos")
        user = self.repository.get_user(auth["id"])
        if user is None:
            raise ValueError("Usuario no encontrado")
        return user, self._new_session(user.id)

    def current_user(self, token: str | None) -> User | None:
        if not token:
            return None
        return self.repository.get_session_user(token)

    def logout(self, token: str | None) -> None:
        if token:
            self.repository.delete_session(token)

    def _new_session(self, user_id: int) -> str:
        token = secrets.token_urlsafe(32)
        self.repository.create_session(token, user_id, int(time.time()) + self.SESSION_SECONDS)
        return token


class PlotService:
    def __init__(self, repository: SQLiteAnalysisRepository) -> None:
        self.repository = repository

    def create(self, user_id: int, name: str, crop_code: str, location: str) -> dict:
        if len(name.strip()) < 2:
            raise ValueError("El nombre del lote debe tener mínimo 2 caracteres")
        try:
            crop = Crop(crop_code)
        except ValueError as exc:
            raise ValueError("Cultivo no soportado") from exc
        return self.repository.create_plot(user_id, name, crop, location).to_dict()

    def list(self, user_id: int) -> list[dict]:
        return self.repository.list_plots(user_id)


class AnalysisService:
    """Caso de uso principal: validar, analizar y persistir una imagen."""

    ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
    MAX_IMAGE_BYTES = 8 * 1024 * 1024

    def __init__(self, analyzer: ImageAnalyzer, repository: SQLiteAnalysisRepository) -> None:
        self.analyzer = analyzer
        self.repository = repository

    def supported_crops(self) -> list[dict]:
        return [{"code": crop.value, "name": crop.display_name} for crop in Crop]

    def create_analysis(
        self,
        user_id: int,
        crop_code: str,
        filename: str,
        content_type: str,
        raw: bytes,
        plot_id: int | None = None,
    ) -> dict:
        crop = self._parse_crop(crop_code)
        self._validate_upload(content_type, raw)
        if plot_id is not None:
            plot = self.repository.get_plot(user_id, plot_id)
            if plot is None:
                raise ValueError("El lote seleccionado no existe")
            crop = plot.crop
        result = self.analyzer.analyze(raw, crop)
        analysis_id = self.repository.save(user_id, crop, filename, result, plot_id)
        saved = self.repository.get(user_id, analysis_id)
        if saved is None:
            raise RuntimeError("No fue posible recuperar el análisis guardado")
        return saved

    def get_analysis(self, user_id: int, analysis_id: int) -> dict | None:
        return self.repository.get(user_id, analysis_id)

    def list_analyses(
        self,
        user_id: int,
        limit: int = 20,
        crop: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        if crop:
            self._parse_crop(crop)
        if status and status not in {"SALUDABLE", "OBSERVACION", "POSIBLE_AFECTACION"}:
            raise ValueError("Estado no soportado")
        return self.repository.list(user_id, max(1, min(limit, 100)), crop, status)

    def stats(self, user_id: int) -> dict:
        return self.repository.stats(user_id)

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
