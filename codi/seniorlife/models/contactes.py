"""Dades de contacte necessàries per generar les alertes d'un usuari."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ContactesAvis:
    id_usuari: str
    nom_usuari: str
    codi_historia_clinica: str
    telefon_metge: str
    id_cuidador: Optional[int] = None
    telefon_cuidador: Optional[str] = None
