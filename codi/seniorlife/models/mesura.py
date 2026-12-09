"""Classe Mesura del model del domini (P9).

Una mesura és una lectura d'un dispositiu IoT sobre una constant vital en
un instant concret. Pot tenir un o diversos valors (p. ex. un ECG en té
molts, la freqüència cardíaca només un).
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Tuple

_MESOS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True)
class Mesura:
    numero_serie: str
    constant_nom: str
    data_hora: datetime
    valors: Tuple[float, ...]
    unitats: str

    def __post_init__(self) -> None:
        # Acceptem una llista, però la guardem com a tupla perquè sigui immutable.
        object.__setattr__(self, "valors", tuple(self.valors))

        if len(self.valors) == 0:
            raise ValueError("Una mesura ha de tenir almenys un valor")
        # Les dates del sistema porten zona horària (DataLegacy, P8).
        if self.data_hora.tzinfo is None:
            raise ValueError("La data_hora de la mesura ha de tenir zona horària")

    @property
    def clau(self) -> Tuple[str, str, datetime]:
        """Identificador de la mesura segons la P9:
        dispositiu + constant vital + segell temporal."""
        return (self.numero_serie, self.constant_nom, self.data_hora)

    def data_legacy(self) -> str:
        """Data en el format de les aplicacions legacy (P8):
        dia i any com a enters, mes amb tres lletres en anglès i zona horària.
        Exemple: '15-Dec-2026 +01:00'.

        El mes es treu d'una taula pròpia (no de strftime) perquè no depengui
        de l'idioma del sistema.
        """
        d = self.data_hora
        zona = d.strftime("%z")                      # '+0100'
        zona = f"{zona[:3]}:{zona[3:]}"              # '+01:00'
        return f"{d.day}-{_MESOS[d.month - 1]}-{d.year} {zona}"
