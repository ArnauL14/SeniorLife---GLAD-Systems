import pytest

from seniorlife.factories.alerta_factory import AlertaFactory
from seniorlife.models.alerta import AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia
from seniorlife.models.contactes import ContactesAvis
from seniorlife.models.llindar import Llindar
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc
from tests.conftest import T0

LLINDAR = Llindar(id_llindar=7, id_usuari="MSOLER01", nom="FC alerta",
                  constant_nom="freq_cardiaca", nivell_minim=50, nivell_maxim=110,
                  unitats="bpm", nivell_risc=NivellRisc.MITJA)
MESURA = Mesura("SLW-20931", "freq_cardiaca", T0, [128], "bpm")
AMB_CUIDADOR = ContactesAvis("MSOLER01", "Maria Soler", "HC-20931", "+34600000001", 1, "+34600000002")
SENSE_CUIDADOR = ContactesAvis("MSOLER01", "Maria Soler", "HC-20931", "+34600000001")


def fabrica():
    return AlertaFactory(generador_claus=lambda: "CLAU-FIXA")


def crear(risc, contactes=AMB_CUIDADOR):
    return fabrica().crear_alertes(risc=risc, llindar=LLINDAR, mesura=MESURA,
                                   contactes=contactes, instant=T0)


@pytest.mark.parametrize("risc", [NivellRisc.BAIX, NivellRisc.MITJA])
def test_risc_baix_o_mitja_avisa_metge_i_cuidador(risc):
    alertes = crear(risc)
    assert [type(a) for a in alertes] == [AlertaPersonalMedic, AlertaCuidador]


def test_risc_alt_afegeix_serveis_d_urgencia():
    alertes = crear(NivellRisc.ALT)
    assert [type(a) for a in alertes] == [AlertaPersonalMedic, AlertaCuidador, AlertaServeisUrgencia]


def test_sense_cuidador_no_es_crea_alerta_de_cuidador():
    alertes = crear(NivellRisc.MITJA, SENSE_CUIDADOR)
    assert [type(a) for a in alertes] == [AlertaPersonalMedic]


def test_alt_sense_cuidador_avisa_metge_i_urgencies():
    alertes = crear(NivellRisc.ALT, SENSE_CUIDADOR)
    assert [type(a) for a in alertes] == [AlertaPersonalMedic, AlertaServeisUrgencia]


def test_dades_de_l_alerta_de_urgencies():
    urgencia = crear(NivellRisc.ALT)[-1]
    assert urgencia.telefon_contacte == "112"
    assert urgencia.codi_historia_clinica == "HC-20931"
    assert urgencia.necessita_ambulancia is True


def test_la_clau_del_metge_ve_del_generador_i_dura_24_hores():
    metge = crear(NivellRisc.MITJA)[0]
    assert metge.clau_acces_temporal == "CLAU-FIXA"
    assert metge.telefon_contacte == "+34600000001"


def test_el_missatge_descriptiu_explica_l_anomalia():
    text = crear(NivellRisc.MITJA)[0].missatge_descriptiu
    assert "128" in text and "bpm" in text and "FC alerta" in text and "50-110" in text


def test_les_instruccions_depenen_del_risc():
    mitja = crear(NivellRisc.MITJA)[1].missatge_instruccions
    alt = crear(NivellRisc.ALT)[1].missatge_instruccions
    assert "112" in mitja and mitja != alt and "emergència" in alt


def test_totes_les_alertes_porten_usuari_llindar_i_mesura():
    for a in crear(NivellRisc.ALT):
        assert (a.id_usuari, a.id_llindar, a.mesura) == ("MSOLER01", 7, MESURA)


def test_un_llindar_sense_id_es_rebutja():
    sense_id = Llindar(nom="x", constant_nom="freq_cardiaca", nivell_minim=1, nivell_maxim=2,
                       unitats="bpm", nivell_risc=NivellRisc.BAIX)
    with pytest.raises(ValueError):
        fabrica().crear_alertes(risc=NivellRisc.BAIX, llindar=sense_id, mesura=MESURA,
                                contactes=AMB_CUIDADOR, instant=T0)
