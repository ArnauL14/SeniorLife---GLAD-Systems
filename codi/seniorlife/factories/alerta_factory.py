"""AlertaFactory: patró Factory.

Decideix QUINES alertes cal crear i amb QUINES dades, segons el nivell de risc
(DCUS UC-03, passos 3-4 i escenari 3a):

  - sempre:                    AlertaPersonalMedic  (amb clau d'accés de 24 h)
  - si hi ha cuidador:         AlertaCuidador       (amb instruccions)
  - només si el risc és ALT:   AlertaServeisUrgencia (112, ambulància, codi història)
"""
import secrets
from datetime import datetime
from typing import Callable, List, Optional

from seniorlife.models.alerta import (
    Alerta, AlertaCuidador, AlertaPersonalMedic, AlertaServeisUrgencia,
)
from seniorlife.models.contactes import ContactesAvis
from seniorlife.models.llindar import Llindar
from seniorlife.models.mesura import Mesura
from seniorlife.models.nivell_risc import NivellRisc

TELEFON_EMERGENCIES = "112"


class AlertaFactory:
    def __init__(self, generador_claus: Optional[Callable[[], str]] = None) -> None:
        # Injectable perquè els tests puguin fixar la clau.
        self._nova_clau = generador_claus or (lambda: secrets.token_urlsafe(9))

    def crear_alertes(self, *, risc: NivellRisc, llindar: Llindar, mesura: Mesura,
                      contactes: ContactesAvis, instant: datetime) -> List[Alerta]:
        if llindar.id_llindar is None:
            raise ValueError("El llindar ha d'estar desat (id_llindar) per generar alertes")

        comu = dict(nivell_risc=risc, data_generacio=instant,
                    id_usuari=contactes.id_usuari, id_llindar=llindar.id_llindar,
                    mesura=mesura)

        alertes: List[Alerta] = [
            AlertaPersonalMedic(
                telefon_contacte=contactes.telefon_metge,
                clau_acces_temporal=self._nova_clau(),
                missatge_descriptiu=self._descripcio(llindar, mesura, risc),
                **comu,
            )
        ]
        if contactes.id_cuidador is not None and contactes.telefon_cuidador:
            alertes.append(AlertaCuidador(
                telefon_contacte=contactes.telefon_cuidador,
                id_cuidador=contactes.id_cuidador,
                missatge_instruccions=self._instruccions(risc, contactes.nom_usuari),
                **comu,
            ))
        if risc == NivellRisc.ALT:
            alertes.append(AlertaServeisUrgencia(
                telefon_contacte=TELEFON_EMERGENCIES,
                necessita_ambulancia=True,   # simplificació: tot risc ALT demana ambulància
                codi_historia_clinica=contactes.codi_historia_clinica,
                **comu,
            ))
        return alertes

    @staticmethod
    def _descripcio(llindar: Llindar, mesura: Mesura, risc: NivellRisc) -> str:
        valors = ", ".join(f"{v:g}" for v in mesura.valors)
        return (f"{mesura.constant_nom}: {valors} {mesura.unitats} fora del llindar "
                f"'{llindar.nom}' ({llindar.nivell_minim:g}-{llindar.nivell_maxim:g} "
                f"{llindar.unitats}), risc {risc.name}")

    @staticmethod
    def _instruccions(risc: NivellRisc, nom_usuari: str) -> str:
        if risc == NivellRisc.ALT:
            return (f"Alerta greu: s'han avisat els serveis d'emergència. "
                    f"Contacta amb {nom_usuari} i dirigeix-te al seu domicili si pots.")
        if risc == NivellRisc.MITJA:
            return (f"Truca a {nom_usuari} per saber com es troba. Si té mal al pit "
                    f"o li costa respirar, truca al 112.")
        return f"Vigila com es troba {nom_usuari}. Truca-la si ho consideres necessari."
