"""Connexió a la base de dades SQLite. Patró Singleton per a l'aplicació.

Els tests creen `Database(":memory:")` directament, per tenir una BD aïllada
cada vegada; l'aplicació real usa `Database.instance()`.
"""
import sqlite3
from pathlib import Path
from typing import Optional

from seniorlife.config import Config


class Database:
    _instance = None

    def __init__(self, path: str = ":memory:") -> None:
        # check_same_thread=False: FastAPI/Starlette poden usar fils diferents.
        self._con = sqlite3.connect(path, check_same_thread=False)
        self._con.row_factory = sqlite3.Row
        self._con.execute("PRAGMA foreign_keys = ON")

    @property
    def con(self) -> sqlite3.Connection:
        return self._con

    def inicialitzar(self, schema: Path, seed: Optional[Path] = None) -> None:
        """Crea les taules (i hi carrega les dades d'exemple) si la BD és buida."""
        existeix = self._con.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='usuari'"
        ).fetchone()
        if existeix:
            return
        self._con.executescript(schema.read_text(encoding="utf-8"))
        if seed is not None:
            self._con.executescript(seed.read_text(encoding="utf-8"))
        self._con.commit()

    def tancar(self) -> None:
        self._con.close()

    @classmethod
    def instance(cls, path: Optional[str] = None) -> "Database":
        if cls._instance is None:
            cls._instance = cls(path or Config.instance().db_path)
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Només per als tests."""
        if cls._instance is not None:
            cls._instance.tancar()
        cls._instance = None
