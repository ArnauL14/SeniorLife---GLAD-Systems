from datetime import datetime, timedelta, timezone

import pytest

from seniorlife.models.mesura import Mesura

CET = timezone(timedelta(hours=1))


def fc(valors=(72,), **canvis) -> Mesura:
    dades = dict(
        numero_serie="SLW-20931",
        constant_nom="freq_cardiaca",
        data_hora=datetime(2026, 12, 15, 14, 25, tzinfo=CET),
        valors=valors,
        unitats="bpm",
    )
    dades.update(canvis)
    return Mesura(**dades)


def test_mesura_valida_amb_un_valor():
    assert fc().valors == (72,)


def test_mesura_amb_diversos_valors():
    assert len(fc(valors=[0.1, 0.85, -0.15]).valors) == 3


def test_els_valors_es_guarden_com_a_tupla():
    assert isinstance(fc(valors=[72]).valors, tuple)


def test_sense_valors_es_rebutja():
    with pytest.raises(ValueError):
        fc(valors=[])


def test_data_sense_zona_horaria_es_rebutja():
    with pytest.raises(ValueError):
        fc(data_hora=datetime(2026, 12, 15, 14, 25))


def test_la_clau_es_dispositiu_constant_i_data_hora():
    m = fc()
    assert m.clau == ("SLW-20931", "freq_cardiaca", m.data_hora)


def test_dues_mesures_amb_la_mateixa_clau_i_valors_son_iguals():
    assert fc() == fc()


def test_data_legacy():
    assert fc().data_legacy() == "15-Dec-2026 +01:00"


def test_data_legacy_dia_d_una_xifra_i_altre_mes():
    m = fc(data_hora=datetime(2027, 3, 4, 9, 0, tzinfo=CET))
    assert m.data_legacy() == "4-Mar-2027 +01:00"
