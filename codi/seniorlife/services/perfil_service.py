"""UC-04 (passos 11 i 13): configurar llindars i validar el perfil mèdic."""
from typing import List

from seniorlife.errors import Conflicte, NoTrobat
from seniorlife.models.llindar import Llindar
from seniorlife.models.nivell_risc import NivellRisc
from seniorlife.repositories.interfaces import LlindarRepository, PerfilRepository


class PerfilService:
    def __init__(self, perfils: PerfilRepository, llindars: LlindarRepository) -> None:
        self._perfils = perfils
        self._llindars = llindars

    def _exigir_perfil(self, id_usuari: str) -> str:
        estat = self._perfils.estat(id_usuari)
        if estat is None:
            raise NoTrobat(f"L'usuari {id_usuari} no té perfil mèdic")
        return estat

    def estat_perfil(self, id_usuari: str) -> str:
        """Retorna l'estat actual del perfil mèdic ('PENDENT_VALIDACIO' o 'ACTIU')."""
        return self._exigir_perfil(id_usuari)

    def afegir_llindar(self, id_usuari: str, nom: str, constant_nom: str, nivell_minim: float,
                       nivell_maxim: float, unitats: str, nivell_risc: str) -> Llindar:
        self._exigir_perfil(id_usuari)
        try:
            risc = NivellRisc[nivell_risc.upper()]
        except KeyError:
            raise ValueError(f"Nivell de risc desconegut: '{nivell_risc}' (BAIX, MITJA o ALT)")
        llindar = Llindar(nom=nom, constant_nom=constant_nom, nivell_minim=nivell_minim,
                          nivell_maxim=nivell_maxim, unitats=unitats, nivell_risc=risc,
                          id_usuari=id_usuari)
        return self._llindars.desar(llindar)

    def llindars_de(self, id_usuari: str) -> List[Llindar]:
        self._exigir_perfil(id_usuari)
        return self._llindars.de_usuari(id_usuari)

    def canviar_actiu(self, id_llindar: int, actiu: bool) -> None:
        """L'usuari (o el metge) activa o desactiva un paràmetre (NF003)."""
        if not self._llindars.canviar_actiu(id_llindar, actiu):
            raise NoTrobat(f"Llindar {id_llindar} inexistent")

    def validar_perfil(self, id_usuari: str) -> None:
        """El metge valida el perfil: passa a ACTIU i s'activen les alertes."""
        self._exigir_perfil(id_usuari)
        if not any(ll.actiu for ll in self._llindars.de_usuari(id_usuari)):
            raise Conflicte("No es pot validar el perfil sense cap llindar actiu configurat")
        self._perfils.activar(id_usuari)