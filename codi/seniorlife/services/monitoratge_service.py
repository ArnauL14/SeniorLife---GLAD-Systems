"""Cas d'ús UC-03: Monitoritzar constants vitals i generar alarmes.

Orquestra els passos de la DCUS:
  1-2. rebre la mesura, desar-la i comparar-la amb els llindars
  3-4. determinar el risc, generar les alertes i notificar-les
  5.   confirmació del destinatari
  5a.  escalat si ningú confirma a temps
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, List, Optional, Sequence

from seniorlife.errors import NoTrobat, PerfilNoActiu
from seniorlife.factories.alerta_factory import AlertaFactory
from seniorlife.models.alerta import Alerta
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc
from seniorlife.notifications.base import Notificador
from seniorlife.repositories.interfaces import (
    AlertaRepository, DispositiuRepository, LlindarRepository,
    MesuraRepository, PerfilRepository,
)


def rellotge_sistema() -> datetime:
    return datetime.now(timezone.utc).astimezone()


@dataclass
class ResultatMesura:
    mesura: Mesura
    risc: Optional[NivellRisc] = None
    alertes: List[Alerta] = field(default_factory=list)


class MonitoratgeService:
    def __init__(self, dispositius: DispositiuRepository, perfils: PerfilRepository,
                 llindars: LlindarRepository, mesures: MesuraRepository,
                 alertes: AlertaRepository, factory: AlertaFactory,
                 notificadors: Sequence[Notificador],
                 rellotge: Callable[[], datetime] = rellotge_sistema,
                 minuts_escalat: int = 15) -> None:
        self._dispositius = dispositius
        self._perfils = perfils
        self._llindars = llindars
        self._mesures = mesures
        self._alertes = alertes
        self._factory = factory
        self._notificadors = list(notificadors)
        self._rellotge = rellotge          # injectable: els tests controlen el temps
        self._minuts_escalat = minuts_escalat

    # --- passos 1 a 4 ------------------------------------------------------
    def processar_mesura(self, mesura: Mesura) -> ResultatMesura:
        id_usuari = self._dispositius.usuari_de(mesura.numero_serie)
        if id_usuari is None:
            raise NoTrobat(f"Dispositiu desconegut: {mesura.numero_serie}")
        if not self._dispositius.monitoritza(mesura.numero_serie, mesura.constant_nom):
            raise ValueError(f"El dispositiu {mesura.numero_serie} no mesura '{mesura.constant_nom}'")
        # Precondició d'UC-03: perfil mèdic validat.
        if self._perfils.estat(id_usuari) != "ACTIU":
            raise PerfilNoActiu(f"L'usuari {id_usuari} no té el perfil mèdic validat")

        # S'avalua ABANS de desar: una mesura amb unitats incorrectes no s'ha de guardar.
        avaluacions = [(ll, ll.risc_per_mesura(mesura))
                       for ll in self._llindars.actius(id_usuari, mesura.constant_nom)]
        self._mesures.desar(mesura)

        fora_de_rang = [(ll, r) for ll, r in avaluacions if r is not None]
        if not fora_de_rang:
            return ResultatMesura(mesura)               # escenari 2a: només es desa

        # Si se superen diversos llindars, mana el de risc més alt.
        llindar, risc = max(fora_de_rang, key=lambda parell: parell[1])
        contactes = self._perfils.contactes(id_usuari)
        alertes = self._factory.crear_alertes(
            risc=risc, llindar=llindar, mesura=mesura,
            contactes=contactes, instant=self._rellotge())
        alertes = [self._alertes.desar(a) for a in alertes]
        for a in alertes:
            self._notificar(a)
        return ResultatMesura(mesura, risc, alertes)

    # --- pas 5 -------------------------------------------------------------
    def confirmar_alerta(self, id_alerta: int) -> Alerta:
        alerta = self._alertes.per_id(id_alerta)
        if alerta is None:
            raise NoTrobat(f"Alerta {id_alerta} inexistent")
        alerta.confirmar(self._rellotge())
        self._alertes.actualitzar_estat(alerta)
        return alerta

    # --- escenari 5a -------------------------------------------------------
    def escalar_pendents(self) -> List[Alerta]:
        """Reenvia les alertes que fa massa que esperen confirmació.

        Simplificació del prototip: es reenvia la mateixa alerta pels notificadors
        i queda marcada ESCALADA; no es modela la cadena de "següent contacte".
        """
        limit = timedelta(minutes=self._minuts_escalat)
        ara = self._rellotge()
        escalades = []
        for a in self._alertes.pendents():
            if ara - a.data_generacio >= limit:
                a.escalar()
                self._alertes.actualitzar_estat(a)
                self._notificar(a)
                escalades.append(a)
        return escalades

    def alertes_de(self, id_usuari: str) -> List[Alerta]:
        return self._alertes.de_usuari(id_usuari)

    def _notificar(self, alerta: Alerta) -> None:
        for n in self._notificadors:
            n.notificar(alerta)
