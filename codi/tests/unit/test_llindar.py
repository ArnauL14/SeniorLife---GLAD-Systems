import pytest

from seniorlife.models.llindar import Llindar
from seniorlife.models.nivell_risc import NivellRisc


def fc_alerta(**canvis) -> Llindar:
    """Llindar de freqüència cardíaca 50-110 bpm, risc MITJA (com al seed)."""
    dades = dict(
        nom="FC alerta",
        constant_nom="freq_cardiaca",
        nivell_minim=50,
        nivell_maxim=110,
        unitats="bpm",
        nivell_risc=NivellRisc.MITJA,
    )
    dades.update(canvis)
    return Llindar(**dades)


# --- surt_de_rang ---------------------------------------------------------

def test_valor_dins_del_rang_no_surt():
    assert fc_alerta().surt_de_rang(75) is False


@pytest.mark.parametrize("valor", [50, 110])
def test_els_extrems_compten_com_a_normals(valor):
    assert fc_alerta().surt_de_rang(valor) is False


def test_valor_per_sobre_del_maxim_surt():
    assert fc_alerta().surt_de_rang(128) is True


def test_valor_per_sota_del_minim_surt():
    assert fc_alerta().surt_de_rang(45) is True


# --- risc_per -------------------------------------------------------------

def test_risc_per_valor_normal_es_none():
    assert fc_alerta().risc_per(75) is None


def test_risc_per_valor_fora_de_rang_es_el_del_llindar():
    assert fc_alerta().risc_per(128) == NivellRisc.MITJA


def test_llindar_desactivat_no_genera_risc_encara_que_surti():
    assert fc_alerta(actiu=False).risc_per(200) is None


# --- validació (restricció 7 de la P9) ------------------------------------

def test_minim_major_que_maxim_es_rebutja():
    with pytest.raises(ValueError):
        fc_alerta(nivell_minim=120, nivell_maxim=110)


def test_minim_igual_al_maxim_es_acceptat():
    assert fc_alerta(nivell_minim=100, nivell_maxim=100) is not None


# --- NivellRisc -----------------------------------------------------------

def test_els_nivells_de_risc_es_poden_ordenar():
    assert NivellRisc.BAIX < NivellRisc.MITJA < NivellRisc.ALT
    assert max([NivellRisc.BAIX, NivellRisc.ALT, NivellRisc.MITJA]) == NivellRisc.ALT


def test_el_llindar_es_immutable():
    with pytest.raises(Exception):
        fc_alerta().nivell_maxim = 999


# --- risc_per_mesura ------------------------------------------------------
from datetime import datetime, timedelta, timezone  # noqa: E402

from seniorlife.models.mesura import Mesura  # noqa: E402

_CET = timezone(timedelta(hours=1))


def mesura(valors, constant="freq_cardiaca", unitats="bpm") -> Mesura:
    return Mesura("SLW-20931", constant,
                  datetime(2026, 12, 15, 14, 25, tzinfo=_CET), valors, unitats)


def test_mesura_normal_no_dona_risc():
    assert fc_alerta().risc_per_mesura(mesura([75])) is None


def test_mesura_fora_de_rang_dona_el_risc_del_llindar():
    assert fc_alerta().risc_per_mesura(mesura([128])) == NivellRisc.MITJA


def test_basta_un_valor_fora_de_rang_entre_diversos():
    assert fc_alerta().risc_per_mesura(mesura([70, 72, 130])) == NivellRisc.MITJA


def test_mesura_d_una_altra_constant_es_rebutja():
    with pytest.raises(ValueError):
        fc_alerta().risc_per_mesura(mesura([97], constant="oxigen"))


def test_mesura_amb_unitats_diferents_es_rebutja():
    with pytest.raises(ValueError):
        fc_alerta().risc_per_mesura(mesura([75], unitats="Hz"))
