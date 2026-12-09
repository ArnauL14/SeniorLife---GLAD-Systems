"""Jerarquia Alerta del model del domini (P9).

    Alerta (abstracta)
     ├── AlertaServeisUrgencia   sempre ALT; ambulància sí/no + codi d'història clínica
     ├── AlertaPersonalMedic     clau d'accés temporal de 24 h + missatge descriptiu
     └── AlertaCuidador          missatge d'instruccions per al cuidador designat

Generalització {disjoint, complete}: tota alerta és exactament d'un dels tres tipus.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import ClassVar, Optional

from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc

VALIDESA_CLAU = timedelta(hours=24)


class EstatAlerta(str, Enum):
    """Cicle de vida d'una alerta (escenaris 5 i 5a d'UC-03).
    Els valors coincideixen amb els de la columna `estat` de la BD."""

    PENDENT = "PENDENT"
    ESCALADA = "ESCALADA"
    CONFIRMADA = "CONFIRMADA"


@dataclass
class Alerta(ABC):
    nivell_risc: NivellRisc
    telefon_contacte: str
    data_generacio: datetime
    id_usuari: str
    id_llindar: int
    mesura: Mesura          # la mesura que ha provocat l'alerta

    # Estat que canvia durant la vida de l'alerta: no es passa al constructor.
    id_alerta: Optional[int] = field(default=None, init=False)   # el posa la BD
    estat: EstatAlerta = field(default=EstatAlerta.PENDENT, init=False)
    data_confirmacio: Optional[datetime] = field(default=None, init=False)

    @property
    @abstractmethod
    def tipus(self) -> str:
        """Valor de la columna `tipus` de la BD. Cada subclasse el defineix."""

    def __post_init__(self) -> None:
        # Restricció 5 de la P9: tota alerta té un telèfon de contacte vàlid.
        if not self.telefon_contacte or not self.telefon_contacte.strip():
            raise ValueError("L'alerta necessita un telèfon de contacte")
        if self.data_generacio.tzinfo is None:
            raise ValueError("La data de generació ha de tenir zona horària")

    # --- cicle de vida -----------------------------------------------------

    def escalar(self) -> None:
        """Ningú ha confirmat a temps: es reenvia al contacte següent."""
        if self.estat == EstatAlerta.CONFIRMADA:
            raise ValueError("No es pot escalar una alerta ja confirmada")
        self.estat = EstatAlerta.ESCALADA

    def confirmar(self, instant: datetime) -> None:
        """El destinatari confirma la recepció (també vàlid després d'escalar)."""
        if self.estat == EstatAlerta.CONFIRMADA:
            raise ValueError("L'alerta ja està confirmada")
        if instant.tzinfo is None:
            raise ValueError("L'hora de confirmació ha de tenir zona horària")
        if instant < self.data_generacio:
            raise ValueError("No es pot confirmar abans de la generació")
        self.estat = EstatAlerta.CONFIRMADA
        self.data_confirmacio = instant


@dataclass
class AlertaServeisUrgencia(Alerta):
    necessita_ambulancia: bool
    codi_historia_clinica: str

    tipus: ClassVar[str] = "SERVEIS_URGENCIA"

    def __post_init__(self) -> None:
        super().__post_init__()
        # Restricció 2 de la P9: una alerta als serveis d'urgència és sempre ALT.
        if self.nivell_risc != NivellRisc.ALT:
            raise ValueError("Una alerta als serveis d'urgència ha de ser de risc ALT")
        if not self.codi_historia_clinica:
            raise ValueError("Cal el codi d'història clínica de l'usuari")


@dataclass
class AlertaPersonalMedic(Alerta):
    clau_acces_temporal: str
    missatge_descriptiu: str

    tipus: ClassVar[str] = "PERSONAL_MEDIC"

    def __post_init__(self) -> None:
        super().__post_init__()
        # Restricció 3 de la P9
        if not self.clau_acces_temporal:
            raise ValueError("Cal una clau d'accés temporal")
        if not self.missatge_descriptiu or not self.missatge_descriptiu.strip():
            raise ValueError("Cal un missatge descriptiu de l'anomalia")

    @property
    def data_caducitat_clau(self) -> datetime:
        """dataCaducitatClau = dataGeneracio + 24 hores."""
        return self.data_generacio + VALIDESA_CLAU

    def clau_valida(self, instant: datetime) -> bool:
        """La clau serveix des de la generació fins a les 24 h exactes (exclòs)."""
        return self.data_generacio <= instant < self.data_caducitat_clau


@dataclass
class AlertaCuidador(Alerta):
    id_cuidador: int
    missatge_instruccions: str

    tipus: ClassVar[str] = "CUIDADOR"

    def __post_init__(self) -> None:
        super().__post_init__()
        # Restricció 4 de la P9: instruccions obligatòries i no buides.
        if not self.missatge_instruccions or not self.missatge_instruccions.strip():
            raise ValueError("Cal un missatge d'instruccions per al cuidador")
