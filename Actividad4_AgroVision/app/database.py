from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

from app.domain import AnalysisResult, AnalysisStatus, Crop, Plot, User


class SQLiteAnalysisRepository:
    """Persistencia SQLite de usuarios, sesiones, lotes y análisis."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or Path(__file__).resolve().parent.parent / "data" / "agrovision.db"

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    token TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    expires_at INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS plots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    crop TEXT NOT NULL,
                    location TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    crop TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    status TEXT NOT NULL,
                    label TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    health_score REAL NOT NULL,
                    green_ratio REAL NOT NULL,
                    yellow_ratio REAL NOT NULL,
                    brown_ratio REAL NOT NULL,
                    dark_ratio REAL NOT NULL,
                    brightness REAL NOT NULL,
                    symptoms TEXT NOT NULL,
                    recommendation TEXT NOT NULL
                );
                """
            )
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(analyses)").fetchall()}
            if "user_id" not in columns:
                conn.execute("ALTER TABLE analyses ADD COLUMN user_id INTEGER")
            if "plot_id" not in columns:
                conn.execute("ALTER TABLE analyses ADD COLUMN plot_id INTEGER")
            conn.commit()

    # ---- Usuarios y sesiones -------------------------------------------------

    def create_user(self, name: str, email: str, password_hash: str, salt: str) -> User:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO users(name,email,password_hash,salt) VALUES(?,?,?,?)",
                (name.strip(), email.strip().lower(), password_hash, salt),
            )
            conn.commit()
            row = conn.execute(
                "SELECT id,name,email,created_at FROM users WHERE id=?", (cur.lastrowid,)
            ).fetchone()
        return self._row_to_user(row)

    def get_user_auth_by_email(self, email: str) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email=?", (email.strip().lower(),)
            ).fetchone()
        return dict(row) if row else None

    def get_user(self, user_id: int) -> User | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id,name,email,created_at FROM users WHERE id=?", (user_id,)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def create_session(self, token: str, user_id: int, expires_at: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO sessions(token,user_id,expires_at) VALUES(?,?,?)",
                (token, user_id, expires_at),
            )
            conn.commit()

    def get_session_user(self, token: str) -> User | None:
        now = int(time.time())
        with self.connect() as conn:
            conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
            row = conn.execute(
                """
                SELECT u.id,u.name,u.email,u.created_at
                FROM sessions s JOIN users u ON u.id=s.user_id
                WHERE s.token=? AND s.expires_at>=?
                """,
                (token, now),
            ).fetchone()
            conn.commit()
        return self._row_to_user(row) if row else None

    def delete_session(self, token: str) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM sessions WHERE token=?", (token,))
            conn.commit()

    # ---- Lotes ---------------------------------------------------------------

    def create_plot(self, user_id: int, name: str, crop: Crop, location: str) -> Plot:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO plots(user_id,name,crop,location) VALUES(?,?,?,?)",
                (user_id, name.strip(), crop.value, location.strip()),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM plots WHERE id=?", (cur.lastrowid,)).fetchone()
        return self._row_to_plot(row)

    def list_plots(self, user_id: int) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT p.*, COUNT(a.id) analysis_count,
                       ROUND(COALESCE(AVG(a.health_score),0),1) avg_score
                FROM plots p
                LEFT JOIN analyses a ON a.plot_id=p.id AND a.user_id=p.user_id
                WHERE p.user_id=?
                GROUP BY p.id
                ORDER BY p.id DESC
                """,
                (user_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_plot(self, user_id: int, plot_id: int) -> Plot | None:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM plots WHERE id=? AND user_id=?", (plot_id, user_id)
            ).fetchone()
        return self._row_to_plot(row) if row else None

    # ---- Análisis ------------------------------------------------------------

    def save(
        self,
        user_id: int,
        crop: Crop,
        filename: str,
        result: AnalysisResult,
        plot_id: int | None = None,
    ) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO analyses (
                    user_id,plot_id,crop,filename,status,label,confidence,health_score,
                    green_ratio,yellow_ratio,brown_ratio,dark_ratio,brightness,symptoms,recommendation
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    user_id,
                    plot_id,
                    crop.value,
                    filename,
                    result.status.value,
                    result.label,
                    result.confidence,
                    result.health_score,
                    result.green_ratio,
                    result.yellow_ratio,
                    result.brown_ratio,
                    result.dark_ratio,
                    result.brightness,
                    json.dumps(result.symptoms, ensure_ascii=False),
                    result.recommendation,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def list(
        self,
        user_id: int,
        limit: int = 20,
        crop: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        clauses = ["a.user_id=?"]
        params: list[object] = [user_id]
        if crop:
            clauses.append("a.crop=?")
            params.append(crop)
        if status:
            clauses.append("a.status=?")
            params.append(status)
        params.append(limit)
        where = " AND ".join(clauses)
        with self.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT a.*, p.name plot_name
                FROM analyses a
                LEFT JOIN plots p ON p.id=a.plot_id
                WHERE {where}
                ORDER BY a.id DESC LIMIT ?
                """,
                params,
            ).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def get(self, user_id: int, analysis_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT a.*, p.name plot_name
                FROM analyses a LEFT JOIN plots p ON p.id=a.plot_id
                WHERE a.id=? AND a.user_id=?
                """,
                (analysis_id, user_id),
            ).fetchone()
        return self._row_to_dict(row) if row else None

    def stats(self, user_id: int) -> dict:
        with self.connect() as conn:
            total = conn.execute(
                "SELECT COUNT(*) FROM analyses WHERE user_id=?", (user_id,)
            ).fetchone()[0]
            healthy = conn.execute(
                "SELECT COUNT(*) FROM analyses WHERE user_id=? AND status=?",
                (user_id, AnalysisStatus.HEALTHY.value),
            ).fetchone()[0]
            observation = conn.execute(
                "SELECT COUNT(*) FROM analyses WHERE user_id=? AND status=?",
                (user_id, AnalysisStatus.OBSERVATION.value),
            ).fetchone()[0]
            affected = conn.execute(
                "SELECT COUNT(*) FROM analyses WHERE user_id=? AND status=?",
                (user_id, AnalysisStatus.POSSIBLE_AFFECTATION.value),
            ).fetchone()[0]
            avg_score = conn.execute(
                "SELECT ROUND(COALESCE(AVG(health_score),0),1) FROM analyses WHERE user_id=?",
                (user_id,),
            ).fetchone()[0]
            crop_rows = conn.execute(
                "SELECT crop,COUNT(*) count FROM analyses WHERE user_id=? GROUP BY crop ORDER BY count DESC",
                (user_id,),
            ).fetchall()
        pct = lambda n: round((n * 100 / total), 1) if total else 0.0
        return {
            "total": total,
            "healthy": healthy,
            "observation": observation,
            "affected": affected,
            "healthy_pct": pct(healthy),
            "observation_pct": pct(observation),
            "affected_pct": pct(affected),
            "avg_score": avg_score,
            "crop_counts": [dict(row) for row in crop_rows],
        }

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> dict:
        result = dict(row)
        result["symptoms"] = json.loads(result["symptoms"])
        return result

    @staticmethod
    def _row_to_user(row: sqlite3.Row) -> User:
        return User(id=row["id"], name=row["name"], email=row["email"], created_at=row["created_at"])

    @staticmethod
    def _row_to_plot(row: sqlite3.Row) -> Plot:
        return Plot(
            id=row["id"],
            user_id=row["user_id"],
            name=row["name"],
            crop=Crop(row["crop"]),
            location=row["location"],
            created_at=row["created_at"],
        )
