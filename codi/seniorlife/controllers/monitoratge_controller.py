"""Controller (MVC): només rep la petició HTTP, delega al servei i respon."""
from datetime import datetime
from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

from seniorlife.controllers.serialitzadors import alerta_a_dict, mesura_a_dict
from seniorlife.models.mesura import Mesura
from seniorlife.services.monitoratge_service import MonitoratgeService


class MesuraIn(BaseModel):
    numero_serie: str
    constant_nom: str
    data_hora: datetime          # ISO 8601 amb zona horària, p. ex. 2026-12-15T14:25:00+01:00
    valors: List[float]
    unitats: str


def crear_router(servei: MonitoratgeService) -> APIRouter:
    router = APIRouter(tags=["Monitoratge i alarmes (UC-03)"])

    @router.post("/mesures", status_code=201)
    async def rebre_mesura(dades: MesuraIn):
        """Un wearable envia una mesura. Si surt de llindar, es generen les alertes."""
        mesura = Mesura(dades.numero_serie, dades.constant_nom, dades.data_hora,
                        dades.valors, dades.unitats)
        resultat = servei.processar_mesura(mesura)
        return {"mesura": mesura_a_dict(resultat.mesura),
                "risc": resultat.risc.name if resultat.risc else None,
                "alertes": [alerta_a_dict(a) for a in resultat.alertes]}

    @router.get("/usuaris/{id_usuari}/alertes")
    async def alertes_de_usuari(id_usuari: str):
        return [alerta_a_dict(a) for a in servei.alertes_de(id_usuari)]

    @router.post("/alertes/{id_alerta}/confirmacio")
    async def confirmar_alerta(id_alerta: int):
        """El destinatari confirma la recepció de l'alerta."""
        return alerta_a_dict(servei.confirmar_alerta(id_alerta))

    @router.post("/alertes/escalament")
    async def escalar_alertes():
        """Reenvia les alertes pendents que superen el temps d'espera."""
        return [alerta_a_dict(a) for a in servei.escalar_pendents()]

    return router
