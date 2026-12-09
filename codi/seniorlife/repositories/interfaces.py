"""Contractes dels repositoris (patró Repository + inversió de dependències).

Els serveis només coneixen aquestes interfícies; el SQL queda tot a
`sqlite_repositories.py`. Si demà es canvia SQLite per PostgreSQL, només cal
una nova implementació.
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from seniorlife.models.alerta import Alerta
from seniorlife.models.contactes import ContactesAvis
from seniorlife.models.llindar import Llindar
from seniorlife.models.mesura import Mesura


class PerfilRepository(ABC):
    @abstractmethod
    def estat(self, id_usuari: str) -> Optional[str]:
        """'ACTIU', 'PENDENT_VALIDACIO' o None si l'usuari no té perfil."""

    @abstractmethod
    def contactes(self, id_usuari: str) -> Optional[ContactesAvis]:
        """Metge assignat i cuidador designat, o None si no hi ha perfil."""

    @abstractmethod
    def activar(self, id_usuari: str) -> None:
        """Passa el perfil a ACTIU (alta del monitoratge, UC-04 pas 14)."""


class DispositiuRepository(ABC):
    @abstractmethod
    def usuari_de(self, numero_serie: str) -> Optional[str]:
        """Usuari propietari del dispositiu, o None si no existeix."""

    @abstractmethod
    def monitoritza(self, numero_serie: str, constant_nom: str) -> bool:
        """El dispositiu està configurat per mesurar aquesta constant?"""


class LlindarRepository(ABC):
    @abstractmethod
    def desar(self, llindar: Llindar) -> Llindar:
        """Insereix el llindar i el retorna amb el seu id."""

    @abstractmethod
    def actius(self, id_usuari: str, constant_nom: str) -> List[Llindar]: ...

    @abstractmethod
    def de_usuari(self, id_usuari: str) -> List[Llindar]: ...

    @abstractmethod
    def canviar_actiu(self, id_llindar: int, actiu: bool) -> bool:
        """Activa/desactiva un llindar. False si no existeix."""


class MesuraRepository(ABC):
    @abstractmethod
    def desar(self, mesura: Mesura) -> None: ...

    @abstractmethod
    def obtenir(self, numero_serie: str, constant_nom: str, data_hora: str) -> Optional[Mesura]: ...


class AlertaRepository(ABC):
    @abstractmethod
    def desar(self, alerta: Alerta) -> Alerta:
        """Insereix l'alerta, li assigna l'id i la retorna."""

    @abstractmethod
    def per_id(self, id_alerta: int) -> Optional[Alerta]: ...

    @abstractmethod
    def de_usuari(self, id_usuari: str) -> List[Alerta]: ...

    @abstractmethod
    def pendents(self) -> List[Alerta]: ...

    @abstractmethod
    def actualitzar_estat(self, alerta: Alerta) -> None: ...
