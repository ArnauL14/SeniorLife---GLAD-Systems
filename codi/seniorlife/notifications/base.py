"""Contracte dels notificadors (patró Observer).

El servei de monitoratge no sap com s'envien els avisos: només crida
`notificar(alerta)` a tots els notificadors registrats. En producció hi hauria
un notificador SMS, un de trucada automàtica, un de push...
"""
from abc import ABC, abstractmethod

from seniorlife.models.alerta import Alerta


class Notificador(ABC):
    @abstractmethod
    def notificar(self, alerta: Alerta) -> None:
        """Envia l'alerta al seu destinatari (o la reenvia si està escalada)."""
