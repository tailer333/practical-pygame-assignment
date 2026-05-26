"""SQLite leaderboard for top-5 players."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Tuple


class Leaderboard:
    """Handles saving scores and reading the top-5 players."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            db_path = Path(__file__).resolve().parent / "scores.db"
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    played_at TEXT NOT NULL
                )
                """
            )

    def save_score(self, name: str, score: int) -> None:
        name = name.strip()[:32] or "Игрок"
        played_at = datetime.now().isoformat(timespec="seconds")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO players (name, score, played_at) VALUES (?, ?, ?)",
                (name, score, played_at),
            )

    def get_top5(self) -> List[Tuple[str, int, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT name, score, played_at
                FROM players
                ORDER BY score DESC, played_at ASC
                LIMIT 5
                """
            ).fetchall()
        return [(row["name"], row["score"], row["played_at"]) for row in rows]
