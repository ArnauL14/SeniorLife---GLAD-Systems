"""Controller (MVC) de la configuració del monitoratge (UC-04, passos 11 i 13)."""
from fastapi import APIRouter
from pydantic import BaseModel

from seniorlife.controllers.serialitzadors import llindar_a_dict
from seniorlife.services.perfil_service import PerfilService


class LlindarIn(BaseModel):
    nom: str
    constant_nom: str
    nivell_minim: float
    nivell_maxim: float
    unitats: str
    nivell_risc: str            # BAIX, MITJA o ALT


class ActiuIn(BaseModel):
    actiu: bool


def crear_router(servei: PerfilService) -> APIRouter:
    router = APIRouter(tags=["Perfil mèdic i llindars (UC-04)"])

    @router.get("/usuaris/{id_usuari}/perfil")
    async def obtenir_perfil(id_usuari: str):
        return {"id_usuari": id_usuari, "estat": servei.estat_perfil(id_usuari)}

    @router.get("/usuaris/{id_usuari}/llindars")
    async def llistar_llindars(id_usuari: str):
        return [llindar_a_dict(ll) for ll in servei.llindars_de(id_usuari)]

    @router.post("/usuaris/{id_usuari}/llindars", status_code=201)
    async def afegir_llindar(id_usuari: str, dades: LlindarIn):
        return llindar_a_dict(servei.afegir_llindar(id_usuari, **dades.model_dump()))

    @router.patch("/llindars/{id_llindar}")
    async def activar_desactivar(id_llindar: int, dades: ActiuIn):
        servei.canviar_actiu(id_llindar, dades.actiu)
        return {"id_llindar": id_llindar, "actiu": dades.actiu}

    @router.post("/usuaris/{id_usuari}/perfil/validacio")
    async def validar_perfil(id_usuari: str):
        servei.validar_perfil(id_usuari)
        return {"id_usuari": id_usuari, "estat": "ACTIU"}

    return router