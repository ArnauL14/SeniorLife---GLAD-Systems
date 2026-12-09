import pytest

from seniorlife.config import Config
from seniorlife.db import Database


@pytest.fixture(autouse=True)
def neteja():
    Config.reset(); Database.reset()
    yield
    Config.reset(); Database.reset()


def test_config_es_singleton():
    assert Config.instance() is Config.instance()


def test_config_llegeix_l_entorn(monkeypatch):
    monkeypatch.setenv("SENIORLIFE_MINUTS_ESCALAT", "3")
    assert Config.instance().minuts_escalat == 3


def test_database_es_singleton():
    assert Database.instance(":memory:") is Database.instance()


def test_reset_crea_una_instancia_nova():
    primera = Database.instance(":memory:")
    Database.reset()
    assert Database.instance(":memory:") is not primera
