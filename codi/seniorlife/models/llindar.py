"""Classe Llindar del model del domini (P9).

Un llindar defineix l'interval [nivell_minim, nivell_maxim] dins del qual
una constant vital es considera normal per a un usuari concret, i el nivell
de risc que té sortir-ne.
"""
from dataclasses import dataclass
from typing import Optional

from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc


@dataclass(frozen=True)
class Llindar:
    nom: str
    constant_nom: str
    nivell_minim: float
    nivell_maxim: float
    unitats: str
    nivell_risc: NivellRisc
    actiu: bool = True
    id_llindar: Optional[int] = None   # el posa la BD en inserir
    id_usuari: Optional[str] = None

    def __post_init__(self) -> None:
        # Restricció d'integritat 7 de la P9: nivellMinim <= nivellMaxim
        if self.nivell_minim > self.nivell_maxim:
            raise ValueError(
                f"Llindar '{self.nom}': el mínim ({self.nivell_minim}) "
                f"no pot ser superior al màxim ({self.nivell_maxim})"
            )

    def surt_de_rang(self, valor: float) -> bool:
        """True si el valor és estrictament fora de l'interval.

        Els extrems compten com a normals: amb un llindar de 50 a 110,
        tant 50 com 110 són valors acceptables.
        """
        return valor < self.nivell_minim or valor > self.nivell_maxim

    def risc_per(self, valor: float) -> Optional[NivellRisc]:
        """Nivell de risc que provoca aquest valor, o None si no cal alertar.

        Retorna None si el valor és normal o si el llindar està desactivat
        (l'usuari l'ha apagat, NF003).
        """
        if not self.actiu:
            return None
        if self.surt_de_rang(valor):
            return self.nivell_risc
        return None

    def risc_per_mesura(self, mesura: Mesura) -> Optional[NivellRisc]:
        """Risc més alt que provoca la mesura amb aquest llindar, o None.

        Una mesura pot portar diversos valors; n'hi ha prou que un surti de
        rang perquè compti. Es comprova que la mesura sigui de la mateixa
        constant i en les mateixes unitats que el llindar (restricció 7 de la P9).
        """
        if mesura.constant_nom != self.constant_nom:
            raise ValueError(
                f"El llindar '{self.nom}' és de '{self.constant_nom}', "
                f"no de '{mesura.constant_nom}'"
            )
        if mesura.unitats != self.unitats:
            raise ValueError(
                f"Unitats diferents: llindar en '{self.unitats}', "
                f"mesura en '{mesura.unitats}'"
            )
        riscos = [r for v in mesura.valors if (r := self.risc_per(v)) is not None]
        return max(riscos) if riscos else None
