"""Notificador simulat: escriu al log i guarda el que ha 'enviat'.
Substitueix les trucades i missatges reals durant el prototip i els tests."""
import logging
from typing import List

from seniorlife.models.alerta import (
    Alerta, AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia, EstatAlerta,
)
from seniorlife.notifications.base import Notificador

log = logging.getLogger("seniorlife.notificacions")


class NotificadorFake(Notificador):
    def __init__(self) -> None:
        self.enviats: List[Alerta] = []

    def notificar(self, alerta: Alerta) -> None:
        self.enviats.append(alerta)
        reenvio = " [REENVIAMENT per falta de confirmació]" if alerta.estat == EstatAlerta.ESCALADA else ""
        log.info("%s%s", self._text(alerta), reenvio)

    @staticmethod
    def _text(a: Alerta) -> str:
        cap = f"[{a.nivell_risc.name}] {a.telefon_contacte}"
        if isinstance(a, AlertaServeisUrgencia):
            return (f"{cap} TRUCADA AUTOMÀTICA a emergències · ambulància: "
                    f"{'sí' if a.necessita_ambulancia else 'no'} · història clínica {a.codi_historia_clinica}")
        if isinstance(a, AlertaPersonalMedic):
            return f"{cap} METGE · clau {a.clau_acces_temporal} (24 h) · {a.missatge_descriptiu}"
        if isinstance(a, AlertaCuidador):
            return f"{cap} CUIDADOR · {a.missatge_instruccions}"
        return f"{cap} {a.tipus}"
