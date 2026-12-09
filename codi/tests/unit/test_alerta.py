from datetime import datetime, timedelta, timezone

import pytest

from seniorlife.models.alerta import (
    Alerta, AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia, EstatAlerta,
)
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc

CET = timezone(timedelta(hours=1))
T0 = datetime(2026, 12, 15, 14, 25, tzinfo=CET)
MESURA = Mesura("SLW-20931", "freq_cardiaca", T0, [128], "bpm")


def comu(**canvis):
    dades = dict(nivell_risc=NivellRisc.MITJA, telefon_contacte="+34600000001",
                 data_generacio=T0, id_usuari="MSOLER01", id_llindar=1, mesura=MESURA)
    dades.update(canvis)
    return dades


def urgencia(**canvis):
    return AlertaServeisUrgencia(**comu(nivell_risc=NivellRisc.ALT, **canvis),
                                 necessita_ambulancia=True, codi_historia_clinica="HC-20931")


def metge(**canvis):
    dades = dict(clau_acces_temporal="K-9F3A", missatge_descriptiu="FC 128 bpm, llindar 50-110")
    dades.update(canvis)
    return AlertaPersonalMedic(**comu(), **dades)


def cuidador(**canvis):
    dades = dict(id_cuidador=1, missatge_instruccions="Truca a la Maria i que descansi.")
    dades.update(canvis)
    return AlertaCuidador(**comu(), **dades)


# --- jerarquia ------------------------------------------------------------

def test_alerta_base_no_es_pot_instanciar():
    with pytest.raises(TypeError):
        Alerta(**comu())


@pytest.mark.parametrize("alerta, tipus", [
    (urgencia(), "SERVEIS_URGENCIA"), (metge(), "PERSONAL_MEDIC"), (cuidador(), "CUIDADOR"),
])
def test_cada_subclasse_te_el_seu_tipus(alerta, tipus):
    assert alerta.tipus == tipus
    assert isinstance(alerta, Alerta)


def test_una_alerta_nova_esta_pendent_i_sense_id():
    a = metge()
    assert a.estat == EstatAlerta.PENDENT
    assert a.id_alerta is None and a.data_confirmacio is None


# --- restriccions comunes -------------------------------------------------

@pytest.mark.parametrize("telefon", ["", "   "])
def test_telefon_buit_es_rebutja(telefon):
    with pytest.raises(ValueError):
        AlertaCuidador(**comu(telefon_contacte=telefon), id_cuidador=1, missatge_instruccions="x")


def test_data_sense_zona_es_rebutja():
    with pytest.raises(ValueError):
        AlertaCuidador(**comu(data_generacio=datetime(2026, 12, 15, 14, 25)),
                       id_cuidador=1, missatge_instruccions="x")


# --- serveis d'urgència ---------------------------------------------------

def test_urgencia_alt_es_valida():
    assert urgencia().necessita_ambulancia is True


@pytest.mark.parametrize("risc", [NivellRisc.BAIX, NivellRisc.MITJA])
def test_urgencia_que_no_es_alt_es_rebutja(risc):
    with pytest.raises(ValueError):
        AlertaServeisUrgencia(**comu(nivell_risc=risc),
                              necessita_ambulancia=False, codi_historia_clinica="HC-1")


def test_urgencia_sense_codi_historia_es_rebutja():
    with pytest.raises(ValueError):
        AlertaServeisUrgencia(**comu(nivell_risc=NivellRisc.ALT),
                              necessita_ambulancia=True, codi_historia_clinica="")


# --- personal mèdic: clau de 24 hores -------------------------------------

def test_la_caducitat_de_la_clau_es_24_hores_despres():
    assert metge().data_caducitat_clau == T0 + timedelta(hours=24)


def test_la_clau_es_valida_dins_de_les_24_hores():
    assert metge().clau_valida(T0 + timedelta(hours=23, minutes=59)) is True


def test_la_clau_caduca_a_les_24_hores_exactes():
    assert metge().clau_valida(T0 + timedelta(hours=24)) is False


def test_la_clau_no_es_valida_abans_de_generar_l_alerta():
    assert metge().clau_valida(T0 - timedelta(minutes=1)) is False


def test_metge_sense_clau_o_sense_missatge_es_rebutja():
    with pytest.raises(ValueError):
        metge(clau_acces_temporal="")
    with pytest.raises(ValueError):
        metge(missatge_descriptiu="  ")


# --- cuidador -------------------------------------------------------------

@pytest.mark.parametrize("text", ["", "   "])
def test_cuidador_sense_instruccions_es_rebutja(text):
    with pytest.raises(ValueError):
        cuidador(missatge_instruccions=text)


# --- cicle de vida --------------------------------------------------------

def test_confirmar_deixa_estat_i_hora():
    a = metge()
    a.confirmar(T0 + timedelta(minutes=3))
    assert a.estat == EstatAlerta.CONFIRMADA
    assert a.data_confirmacio == T0 + timedelta(minutes=3)


def test_escalar_i_despres_confirmar():
    a = cuidador()
    a.escalar()
    assert a.estat == EstatAlerta.ESCALADA
    a.confirmar(T0 + timedelta(minutes=10))
    assert a.estat == EstatAlerta.CONFIRMADA


def test_no_es_pot_confirmar_dues_vegades():
    a = metge()
    a.confirmar(T0 + timedelta(minutes=1))
    with pytest.raises(ValueError):
        a.confirmar(T0 + timedelta(minutes=2))


def test_no_es_pot_escalar_una_alerta_confirmada():
    a = metge()
    a.confirmar(T0 + timedelta(minutes=1))
    with pytest.raises(ValueError):
        a.escalar()


def test_no_es_pot_confirmar_abans_de_la_generacio():
    with pytest.raises(ValueError):
        metge().confirmar(T0 - timedelta(minutes=1))


def test_confirmar_sense_zona_horaria_es_rebutja():
    with pytest.raises(ValueError):
        metge().confirmar(datetime(2026, 12, 15, 14, 30))
