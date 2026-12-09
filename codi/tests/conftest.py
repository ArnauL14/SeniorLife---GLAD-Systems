from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from seniorlife.db import Database

SQL = Path(__file__).resolve().parents[1] / "sql"
CET = timezone(timedelta(hours=1))
T0 = datetime(2026, 12, 15, 14, 25, tzinfo=CET)


@pytest.fixture
def db():
    """BD SQLite en memòria, amb l'esquema i les dades d'exemple, nova a cada test."""
    base = Database(":memory:")
    base.inicialitzar(SQL / "schema.sql", SQL / "seed.sql")
    yield base
    base.tancar()
