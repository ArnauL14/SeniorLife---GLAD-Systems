"""Implementacions SQLite dels repositoris. Aquí (i només aquí) hi ha SQL."""
import sqlite3
from dataclasses import replace
from datetime import datetime
from typing import List, Optional

from seniorlife.db import Database
from seniorlife.errors import Conflicte
from seniorlife.models.alerta import (
    Alerta, AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia, EstatAlerta,
)
from seniorlife.models.contactes import ContactesAvis
from seniorlife.models.llindar import Llindar
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc
from seniorlife.repositories.interfaces import (
    AlertaRepository, DispositiuRepository, LlindarRepository,
    MesuraRepository, PerfilRepository,
)


class SqlitePerfilRepository(PerfilRepository):
    def __init__(self, db: Database) -> None:
        self._con = db.con

    def estat(self, id_usuari: str) -> Optional[str]:
        fila = self._con.execute(
            "SELECT estat FROM perfil_medic WHERE id_usuari = ?", (id_usuari,)).fetchone()
        return fila["estat"] if fila else None

    def contactes(self, id_usuari: str) -> Optional[ContactesAvis]:
        fila = self._con.execute(
            """SELECT u.nom AS nom_usuari, u.codi_historia_clinica,
                      m.telefon AS telefon_metge,
                      c.id_cuidador, c.telefon AS telefon_cuidador
               FROM usuari u
               JOIN perfil_medic p     ON p.id_usuari = u.id_usuari
               JOIN personal_medic m   ON m.dni = p.dni_metge
               LEFT JOIN cuidador c    ON c.id_usuari = u.id_usuari
               WHERE u.id_usuari = ?
               ORDER BY c.id_cuidador LIMIT 1""",       # si hi ha diversos cuidadors, el primer
            (id_usuari,)).fetchone()
        if fila is None:
            return None
        return ContactesAvis(
            id_usuari=id_usuari, nom_usuari=fila["nom_usuari"],
            codi_historia_clinica=fila["codi_historia_clinica"],
            telefon_metge=fila["telefon_metge"],
            id_cuidador=fila["id_cuidador"], telefon_cuidador=fila["telefon_cuidador"])

    def activar(self, id_usuari: str) -> None:
        with self._con:
            self._con.execute(
                "UPDATE perfil_medic SET estat = 'ACTIU' WHERE id_usuari = ?", (id_usuari,))


class SqliteDispositiuRepository(DispositiuRepository):
    def __init__(self, db: Database) -> None:
        self._con = db.con

    def usuari_de(self, numero_serie: str) -> Optional[str]:
        fila = self._con.execute(
            "SELECT id_usuari FROM dispositiu_iot WHERE numero_serie = ?",
            (numero_serie,)).fetchone()
        return fila["id_usuari"] if fila else None

    def monitoritza(self, numero_serie: str, constant_nom: str) -> bool:
        return self._con.execute(
            "SELECT 1 FROM dispositiu_constant WHERE numero_serie = ? AND constant_nom = ?",
            (numero_serie, constant_nom)).fetchone() is not None


class SqliteLlindarRepository(LlindarRepository):
    def __init__(self, db: Database) -> None:
        self._con = db.con

    @staticmethod
    def _a_llindar(f: sqlite3.Row) -> Llindar:
        return Llindar(
            id_llindar=f["id_llindar"], id_usuari=f["id_usuari"], nom=f["nom"],
            constant_nom=f["constant_nom"], nivell_minim=f["nivell_minim"],
            nivell_maxim=f["nivell_maxim"], unitats=f["unitats"],
            nivell_risc=NivellRisc[f["nivell_risc"]], actiu=bool(f["actiu"]))

    def desar(self, llindar: Llindar) -> Llindar:
        if llindar.id_usuari is None:
            raise ValueError("El llindar ha de tenir un usuari")
        try:
            with self._con:
                cur = self._con.execute(
                    """INSERT INTO llindar (nom, constant_nom, id_usuari, nivell_minim,
                                            nivell_maxim, unitats, nivell_risc, actiu)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (llindar.nom, llindar.constant_nom, llindar.id_usuari, llindar.nivell_minim,
                     llindar.nivell_maxim, llindar.unitats, llindar.nivell_risc.name,
                     int(llindar.actiu)))
        except sqlite3.IntegrityError as e:
            raise Conflicte(f"No s'ha pogut desar el llindar: {e}") from e
        return replace(llindar, id_llindar=cur.lastrowid)

    def actius(self, id_usuari: str, constant_nom: str) -> List[Llindar]:
        files = self._con.execute(
            "SELECT * FROM llindar WHERE id_usuari = ? AND constant_nom = ? AND actiu = 1 "
            "ORDER BY id_llindar", (id_usuari, constant_nom)).fetchall()
        return [self._a_llindar(f) for f in files]

    def de_usuari(self, id_usuari: str) -> List[Llindar]:
        files = self._con.execute(
            "SELECT * FROM llindar WHERE id_usuari = ? ORDER BY id_llindar",
            (id_usuari,)).fetchall()
        return [self._a_llindar(f) for f in files]

    def canviar_actiu(self, id_llindar: int, actiu: bool) -> bool:
        with self._con:
            cur = self._con.execute(
                "UPDATE llindar SET actiu = ? WHERE id_llindar = ?", (int(actiu), id_llindar))
        return cur.rowcount > 0


class SqliteMesuraRepository(MesuraRepository):
    def __init__(self, db: Database) -> None:
        self._con = db.con

    def desar(self, mesura: Mesura) -> None:
        data = mesura.data_hora.isoformat()
        try:
            with self._con:     # transacció: o es desa tot o res
                self._con.execute(
                    "INSERT INTO mesura (numero_serie, constant_nom, data_hora, unitats) "
                    "VALUES (?, ?, ?, ?)",
                    (mesura.numero_serie, mesura.constant_nom, data, mesura.unitats))
                self._con.executemany(
                    "INSERT INTO mesura_valor (numero_serie, constant_nom, data_hora, posicio, valor) "
                    "VALUES (?, ?, ?, ?, ?)",
                    [(mesura.numero_serie, mesura.constant_nom, data, i, v)
                     for i, v in enumerate(mesura.valors)])
        except sqlite3.IntegrityError as e:
            raise Conflicte(f"No s'ha pogut desar la mesura (potser ja existeix): {e}") from e

    def obtenir(self, numero_serie: str, constant_nom: str, data_hora: str) -> Optional[Mesura]:
        fila = self._con.execute(
            "SELECT unitats FROM mesura WHERE numero_serie = ? AND constant_nom = ? AND data_hora = ?",
            (numero_serie, constant_nom, data_hora)).fetchone()
        if fila is None:
            return None
        valors = self._con.execute(
            "SELECT valor FROM mesura_valor WHERE numero_serie = ? AND constant_nom = ? "
            "AND data_hora = ? ORDER BY posicio", (numero_serie, constant_nom, data_hora)).fetchall()
        return Mesura(numero_serie, constant_nom, datetime.fromisoformat(data_hora),
                      [v["valor"] for v in valors], fila["unitats"])


class SqliteAlertaRepository(AlertaRepository):
    def __init__(self, db: Database, mesures: MesuraRepository) -> None:
        self._con = db.con
        self._mesures = mesures

    def desar(self, alerta: Alerta) -> Alerta:
        m = alerta.mesura
        dades = dict(
            tipus=alerta.tipus, nivell_risc=alerta.nivell_risc.name,
            telefon_contacte=alerta.telefon_contacte,
            data_generacio=alerta.data_generacio.isoformat(),
            id_usuari=alerta.id_usuari, id_llindar=alerta.id_llindar,
            numero_serie=m.numero_serie, constant_nom=m.constant_nom,
            data_hora_mesura=m.data_hora.isoformat(), estat=alerta.estat.value)
        if isinstance(alerta, AlertaServeisUrgencia):
            dades.update(necessita_ambulancia=int(alerta.necessita_ambulancia),
                         codi_historia_clinica=alerta.codi_historia_clinica)
        elif isinstance(alerta, AlertaPersonalMedic):
            dades.update(clau_acces_temporal=alerta.clau_acces_temporal,
                         data_caducitat_clau=alerta.data_caducitat_clau.isoformat(),
                         missatge_descriptiu=alerta.missatge_descriptiu)
        elif isinstance(alerta, AlertaCuidador):
            dades.update(id_cuidador=alerta.id_cuidador,
                         missatge_instruccions=alerta.missatge_instruccions)
        columnes = ", ".join(dades)                       # noms fixos del codi, no d'entrada
        marcadors = ", ".join("?" for _ in dades)
        try:
            with self._con:
                cur = self._con.execute(
                    f"INSERT INTO alerta ({columnes}) VALUES ({marcadors})", tuple(dades.values()))
        except sqlite3.IntegrityError as e:
            raise Conflicte(f"No s'ha pogut desar l'alerta: {e}") from e
        alerta.id_alerta = cur.lastrowid
        return alerta

    def _a_alerta(self, f: sqlite3.Row) -> Alerta:
        mesura = self._mesures.obtenir(f["numero_serie"], f["constant_nom"], f["data_hora_mesura"])
        comu = dict(
            nivell_risc=NivellRisc[f["nivell_risc"]], telefon_contacte=f["telefon_contacte"],
            data_generacio=datetime.fromisoformat(f["data_generacio"]),
            id_usuari=f["id_usuari"], id_llindar=f["id_llindar"], mesura=mesura)
        if f["tipus"] == "SERVEIS_URGENCIA":
            a: Alerta = AlertaServeisUrgencia(
                necessita_ambulancia=bool(f["necessita_ambulancia"]),
                codi_historia_clinica=f["codi_historia_clinica"], **comu)
        elif f["tipus"] == "PERSONAL_MEDIC":
            a = AlertaPersonalMedic(clau_acces_temporal=f["clau_acces_temporal"],
                                    missatge_descriptiu=f["missatge_descriptiu"], **comu)
        else:
            a = AlertaCuidador(id_cuidador=f["id_cuidador"],
                               missatge_instruccions=f["missatge_instruccions"], **comu)
        a.id_alerta = f["id_alerta"]
        a.estat = EstatAlerta(f["estat"])
        a.data_confirmacio = (datetime.fromisoformat(f["data_confirmacio"])
                              if f["data_confirmacio"] else None)
        return a

    def per_id(self, id_alerta: int) -> Optional[Alerta]:
        f = self._con.execute("SELECT * FROM alerta WHERE id_alerta = ?", (id_alerta,)).fetchone()
        return self._a_alerta(f) if f else None

    def de_usuari(self, id_usuari: str) -> List[Alerta]:
        files = self._con.execute(
            "SELECT * FROM alerta WHERE id_usuari = ? ORDER BY id_alerta", (id_usuari,)).fetchall()
        return [self._a_alerta(f) for f in files]

    def pendents(self) -> List[Alerta]:
        files = self._con.execute(
            "SELECT * FROM alerta WHERE estat = 'PENDENT' ORDER BY id_alerta").fetchall()
        return [self._a_alerta(f) for f in files]

    def actualitzar_estat(self, alerta: Alerta) -> None:
        with self._con:
            self._con.execute(
                "UPDATE alerta SET estat = ?, data_confirmacio = ? WHERE id_alerta = ?",
                (alerta.estat.value,
                 alerta.data_confirmacio.isoformat() if alerta.data_confirmacio else None,
                 alerta.id_alerta))
