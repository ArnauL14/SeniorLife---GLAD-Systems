from dataclasses import replace

import pytest

from seniorlife.errors import Conflicte
from seniorlife.factories.alerta_factory import AlertaFactory
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc
from seniorlife.repositories.sqlite_repositories import (
    SqliteAlertaRepository, SqliteDispositiuRepository, SqliteLlindarRepository,
    SqliteMesuraRepository, SqlitePerfilRepository,
)
from tests.conftest import T0


def test_el_seed_es_coherent_amb_l_esquema(db):
    assert db.con.execute("PRAGMA foreign_key_check").fetchall() == []


def test_perfils(db):
    r = SqlitePerfilRepository(db)
    assert r.estat("MSOLER01") == "ACTIU"
    assert r.estat("JPUIG02") == "PENDENT_VALIDACIO"
    assert r.estat("NOEXISTEIX") is None
    c = r.contactes("MSOLER01")
    assert (c.nom_usuari, c.telefon_metge, c.telefon_cuidador) == ("Maria Soler", "+34600000001", "+34600000002")
    assert r.contactes("NOEXISTEIX") is None
    r.activar("JPUIG02")
    assert r.estat("JPUIG02") == "ACTIU"


def test_dispositius(db):
    r = SqliteDispositiuRepository(db)
    assert r.usuari_de("SLW-20931") == "MSOLER01"
    assert r.usuari_de("XXX") is None
    assert r.monitoritza("SLW-20931", "oxigen") is True
    assert r.monitoritza("SLW-20931", "inexistent") is False


def test_llindars_actius_exclouen_el_desactivat(db):
    r = SqliteLlindarRepository(db)
    assert {ll.nom for ll in r.actius("MSOLER01", "freq_cardiaca")} == {"FC alerta", "FC crítica"}
    assert r.actius("MSOLER01", "son") == []                  # desactivat al seed
    assert len(r.de_usuari("MSOLER01")) == 7                  # però existeix


def test_desar_i_activar_llindar(db):
    r = SqliteLlindarRepository(db)
    base = r.actius("MSOLER01", "oxigen")[0]
    nou = r.desar(replace(base, id_llindar=None, nom="Nou"))
    assert nou.id_llindar is not None
    assert r.canviar_actiu(nou.id_llindar, False) is True
    assert nou.nom not in {ll.nom for ll in r.actius("MSOLER01", "oxigen")}
    assert r.canviar_actiu(9999, True) is False


def test_llindar_duplicat_es_conflicte(db):
    r = SqliteLlindarRepository(db)
    existent = r.actius("MSOLER01", "oxigen")[0]
    with pytest.raises(Conflicte):
        r.desar(replace(existent, id_llindar=None))


def test_mesura_amb_diversos_valors_es_recupera_igual(db):
    r = SqliteMesuraRepository(db)
    ecg = Mesura("SLW-20931", "electrocardiograma", T0, [0.1, 0.9, -0.2], "mV")
    r.desar(ecg)
    assert r.obtenir("SLW-20931", "electrocardiograma", T0.isoformat()) == ecg


def test_mesura_duplicada_es_conflicte(db):
    r = SqliteMesuraRepository(db)
    m = Mesura("SLW-20931", "freq_cardiaca", T0, [75], "bpm")
    r.desar(m)
    with pytest.raises(Conflicte):
        r.desar(m)


def test_alertes_dels_tres_tipus_es_desen_i_es_recuperen(db):
    mesures = SqliteMesuraRepository(db)
    alertes = SqliteAlertaRepository(db, mesures)
    llindar = SqliteLlindarRepository(db).actius("MSOLER01", "freq_cardiaca")[0]
    contactes = SqlitePerfilRepository(db).contactes("MSOLER01")
    m = Mesura("SLW-20931", "freq_cardiaca", T0, [150], "bpm")
    mesures.desar(m)
    creades = AlertaFactory(lambda: "K1").crear_alertes(
        risc=NivellRisc.ALT, llindar=llindar, mesura=m, contactes=contactes, instant=T0)
    for a in creades:
        alertes.desar(a)
    recuperades = alertes.de_usuari("MSOLER01")
    assert [a.tipus for a in recuperades] == ["PERSONAL_MEDIC", "CUIDADOR", "SERVEIS_URGENCIA"]
    assert recuperades == creades                      # mateixes dades, ids inclosos
    assert recuperades[0].id_alerta is not None


def test_actualitzar_estat_persisteix(db):
    mesures = SqliteMesuraRepository(db)
    alertes = SqliteAlertaRepository(db, mesures)
    llindar = SqliteLlindarRepository(db).actius("MSOLER01", "freq_cardiaca")[0]
    contactes = SqlitePerfilRepository(db).contactes("MSOLER01")
    m = Mesura("SLW-20931", "freq_cardiaca", T0, [128], "bpm")
    mesures.desar(m)
    a = alertes.desar(AlertaFactory().crear_alertes(
        risc=NivellRisc.MITJA, llindar=llindar, mesura=m, contactes=contactes, instant=T0)[0])
    a.confirmar(T0)
    alertes.actualitzar_estat(a)
    assert alertes.per_id(a.id_alerta).estat.value == "CONFIRMADA"
    assert alertes.pendents() == []
