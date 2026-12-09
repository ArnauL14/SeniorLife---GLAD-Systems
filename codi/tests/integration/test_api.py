"""Proves de l'API completa (controller -> servei -> repositori -> SQLite)."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from seniorlife.app import crear_app
from seniorlife.notifications.fake import NotificadorFake
from tests.conftest import T0


@pytest.fixture
def entorn(db):
    ara = [T0 + timedelta(seconds=1)]                  # rellotge manipulable pels tests
    notificador = NotificadorFake()
    app = crear_app(db, [notificador], rellotge=lambda: ara[0])
    return TestClient(app), notificador, ara, db


def mesura(constant="freq_cardiaca", valor=75, unitats="bpm", segons=0, serie="SLW-20931"):
    return {"numero_serie": serie, "constant_nom": constant, "unitats": unitats,
            "data_hora": (T0 + timedelta(seconds=segons)).isoformat(), "valors": [valor]}


# --- UC-03: escenaris de la DCUS ------------------------------------------

def test_mesura_normal_nomes_es_desa(entorn):
    client, notificador, _, _ = entorn
    r = client.post("/mesures", json=mesura(valor=75))
    assert r.status_code == 201
    assert r.json()["risc"] is None and r.json()["alertes"] == []
    assert notificador.enviats == []


def test_risc_mitja_genera_alertes_per_al_metge_i_el_cuidador(entorn):
    client, notificador, _, _ = entorn
    r = client.post("/mesures", json=mesura(valor=128)).json()
    assert r["risc"] == "MITJA"
    assert [a["tipus"] for a in r["alertes"]] == ["PERSONAL_MEDIC", "CUIDADOR"]
    assert len(notificador.enviats) == 2
    assert r["alertes"][0]["data_caducitat_clau"].startswith("2026-12-16T14:25:01")


def test_risc_alt_avisa_tambe_els_serveis_d_urgencia(entorn):
    client, _, _, _ = entorn
    r = client.post("/mesures", json=mesura(valor=150)).json()
    assert r["risc"] == "ALT"
    assert [a["tipus"] for a in r["alertes"]] == ["PERSONAL_MEDIC", "CUIDADOR", "SERVEIS_URGENCIA"]
    urgencia = r["alertes"][2]
    assert urgencia["telefon_contacte"] == "112" and urgencia["codi_historia_clinica"] == "HC-20931"


def test_si_se_superen_dos_llindars_mana_el_risc_mes_alt(entorn):
    client, _, _, _ = entorn
    # 150 bpm supera 'FC alerta' (MITJA) i 'FC crítica' (ALT)
    assert client.post("/mesures", json=mesura(valor=150)).json()["risc"] == "ALT"


def test_oxigen_baix_dona_mitja_i_critic_dona_alt(entorn):
    client, _, _, _ = entorn
    assert client.post("/mesures", json=mesura("oxigen", 90, "% SpO2")).json()["risc"] == "MITJA"
    assert client.post("/mesures", json=mesura("oxigen", 85, "% SpO2", segons=1)).json()["risc"] == "ALT"


def test_un_llindar_desactivat_s_ignora(entorn):
    client, _, _, _ = entorn
    r = client.post("/mesures", json=mesura("son", 2, "hores"))       # 'Son' desactivat al seed
    assert r.status_code == 201 and r.json()["alertes"] == []


def test_dispositiu_desconegut_es_404(entorn):
    client, _, _, _ = entorn
    assert client.post("/mesures", json=mesura(serie="XXX")).status_code == 404


def test_constant_que_el_dispositiu_no_mesura_es_422(entorn):
    client, _, _, _ = entorn
    assert client.post("/mesures", json=mesura("inexistent")).status_code == 422


def test_unitats_incorrectes_es_422_i_no_es_desa(entorn):
    client, _, _, db = entorn
    assert client.post("/mesures", json=mesura(unitats="Hz", valor=128)).status_code == 422
    assert db.con.execute("SELECT COUNT(*) FROM mesura WHERE data_hora = ?",
                          (T0.isoformat(),)).fetchone()[0] == 0


def test_data_sense_zona_horaria_es_422(entorn):
    client, _, _, _ = entorn
    cos = mesura(); cos["data_hora"] = "2026-12-15T14:25:00"
    assert client.post("/mesures", json=cos).status_code == 422


def test_mesura_repetida_es_409(entorn):
    client, _, _, _ = entorn
    assert client.post("/mesures", json=mesura()).status_code == 201
    assert client.post("/mesures", json=mesura()).status_code == 409


def test_sense_perfil_actiu_no_es_monitoritza(entorn):
    client, _, _, db = entorn
    with db.con:
        db.con.execute("INSERT INTO dispositiu_iot VALUES ('SLW-JOSEP','SL-Watch 2',0.5,300,'JPUIG02')")
        db.con.execute("INSERT INTO dispositiu_constant VALUES ('SLW-JOSEP','freq_cardiaca')")
    r = client.post("/mesures", json=mesura(valor=150, serie="SLW-JOSEP"))
    assert r.status_code == 409


# --- confirmació i escalat ------------------------------------------------

def test_confirmar_una_alerta(entorn):
    client, _, _, _ = entorn
    id_alerta = client.post("/mesures", json=mesura(valor=128)).json()["alertes"][0]["id_alerta"]
    r = client.post(f"/alertes/{id_alerta}/confirmacio")
    assert r.status_code == 200 and r.json()["estat"] == "CONFIRMADA"
    assert client.post(f"/alertes/{id_alerta}/confirmacio").status_code == 422   # ja confirmada


def test_confirmar_una_alerta_inexistent_es_404(entorn):
    assert entorn[0].post("/alertes/999/confirmacio").status_code == 404


def test_escalat_nomes_de_les_alertes_que_porten_massa_temps(entorn):
    client, notificador, ara, _ = entorn
    client.post("/mesures", json=mesura(valor=128))
    assert client.post("/alertes/escalament").json() == []                  # encara no
    ara[0] = T0 + timedelta(minutes=16)
    escalades = client.post("/alertes/escalament").json()
    assert len(escalades) == 2 and all(a["estat"] == "ESCALADA" for a in escalades)
    assert len(notificador.enviats) == 4                                    # 2 inicials + 2 reenviaments


def test_les_alertes_confirmades_no_s_escalen(entorn):
    client, _, ara, _ = entorn
    alertes = client.post("/mesures", json=mesura(valor=128)).json()["alertes"]
    for a in alertes:
        client.post(f"/alertes/{a['id_alerta']}/confirmacio")
    ara[0] = T0 + timedelta(hours=1)
    assert client.post("/alertes/escalament").json() == []


def test_historial_d_alertes(entorn):
    client, _, _, _ = entorn
    client.post("/mesures", json=mesura(valor=128))
    assert len(client.get("/usuaris/MSOLER01/alertes").json()) == 2


# --- UC-04: configuració del monitoratge ----------------------------------

def test_afegir_llindar_i_validar_perfil(entorn):
    client, _, _, db = entorn
    nou = {"nom": "FC", "constant_nom": "freq_cardiaca", "nivell_minim": 55,
           "nivell_maxim": 100, "unitats": "bpm", "nivell_risc": "baix"}
    assert client.post("/usuaris/JPUIG02/llindars", json=nou).status_code == 201
    assert len(client.get("/usuaris/JPUIG02/llindars").json()) == 1
    assert client.post("/usuaris/JPUIG02/perfil/validacio").status_code == 200
    assert db.con.execute("SELECT estat FROM perfil_medic WHERE id_usuari='JPUIG02'").fetchone()[0] == "ACTIU"


def test_no_es_pot_validar_el_perfil_sense_llindars(entorn):
    assert entorn[0].post("/usuaris/JPUIG02/perfil/validacio").status_code == 409


def test_llindar_amb_minim_major_que_maxim_es_422(entorn):
    nou = {"nom": "X", "constant_nom": "freq_cardiaca", "nivell_minim": 120,
           "nivell_maxim": 100, "unitats": "bpm", "nivell_risc": "BAIX"}
    assert entorn[0].post("/usuaris/JPUIG02/llindars", json=nou).status_code == 422


def test_risc_desconegut_es_422(entorn):
    nou = {"nom": "X", "constant_nom": "freq_cardiaca", "nivell_minim": 1,
           "nivell_maxim": 2, "unitats": "bpm", "nivell_risc": "TERRIBLE"}
    assert entorn[0].post("/usuaris/JPUIG02/llindars", json=nou).status_code == 422


def test_usuari_sense_perfil_es_404(entorn):
    assert entorn[0].get("/usuaris/NOEXISTEIX/llindars").status_code == 404


def test_l_usuari_pot_desactivar_un_parametre(entorn):
    client, _, _, _ = entorn
    id_fc = next(ll["id_llindar"] for ll in client.get("/usuaris/MSOLER01/llindars").json()
                 if ll["nom"] == "FC crítica")
    assert client.patch(f"/llindars/{id_fc}", json={"actiu": False}).status_code == 200
    # Sense 'FC crítica', 150 bpm només supera 'FC alerta' -> MITJA
    assert client.post("/mesures", json=mesura(valor=150)).json()["risc"] == "MITJA"
    assert client.patch("/llindars/9999", json={"actiu": True}).status_code == 404
