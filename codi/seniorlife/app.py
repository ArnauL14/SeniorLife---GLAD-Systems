"""Composició de l'aplicació: aquí es creen i es connecten totes les peces."""
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional, Sequence

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse

from seniorlife.config import Config
from seniorlife.controllers import monitoratge_controller, perfil_controller
from seniorlife.db import Database
from seniorlife.errors import Conflicte, NoTrobat
from seniorlife.factories.alerta_factory import AlertaFactory
from seniorlife.notifications.base import Notificador
from seniorlife.notifications.fake import NotificadorFake
from seniorlife.repositories.sqlite_repositories import (
    SqliteAlertaRepository, SqliteDispositiuRepository, SqliteLlindarRepository,
    SqliteMesuraRepository, SqlitePerfilRepository,
)
from seniorlife.services.monitoratge_service import MonitoratgeService, rellotge_sistema
from seniorlife.services.perfil_service import PerfilService
from seniorlife.web_ui import WEB_HTML

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"


def crear_app(database: Optional[Database] = None,
              notificadors: Optional[Sequence[Notificador]] = None,
              rellotge: Callable[[], datetime] = rellotge_sistema) -> FastAPI:
    db = database or Database.instance()
    db.inicialitzar(SQL_DIR / "schema.sql", SQL_DIR / "seed.sql")

    perfils = SqlitePerfilRepository(db)
    dispositius = SqliteDispositiuRepository(db)
    llindars = SqliteLlindarRepository(db)
    mesures = SqliteMesuraRepository(db)
    alertes = SqliteAlertaRepository(db, mesures)

    notificadors = list(notificadors) if notificadors is not None else [NotificadorFake()]
    monitoratge = MonitoratgeService(
        dispositius, perfils, llindars, mesures, alertes, AlertaFactory(),
        notificadors, rellotge, Config.instance().minuts_escalat)
    perfil = PerfilService(perfils, llindars)

    app = FastAPI(title="SeniorLife · GLAD Systems",
                  description="Prototip del mòdul de monitoratge i alarmes (P11).",
                  docs_url=None)
    app.include_router(monitoratge_controller.crear_router(monitoratge))
    app.include_router(perfil_controller.crear_router(perfil))

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index() -> HTMLResponse:
        return HTMLResponse(content=WEB_HTML)

    @app.get("/docs", response_class=HTMLResponse, include_in_schema=False)
    async def custom_docs() -> HTMLResponse:
        base_html = get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} · API Docs",
        ).body.decode("utf-8")

        boto_tornar = """
        <style>
          #tornar-mode-usuari {
            position: fixed;
            top: 12px;
            right: 18px;
            z-index: 9999;
            background: #155eef;
            color: #ffffff;
            text-decoration: none;
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            font-size: 14px;
            font-weight: 600;
            padding: 8px 14px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.18);
          }
          #tornar-mode-usuari:hover {
            background: #004eeb;
          }
        </style>
        <a id="tornar-mode-usuari" href="/">← Tornar al mode usuari</a>
        """
        html_modificat = base_html.replace("<body>", f"<body>{boto_tornar}", 1)
        return HTMLResponse(content=html_modificat)

    # Errors del domini -> codis HTTP
    @app.exception_handler(NoTrobat)
    async def _no_trobat(_: Request, e: NoTrobat):
        return JSONResponse(status_code=404, content={"detail": str(e)})

    @app.exception_handler(Conflicte)
    async def _conflicte(_: Request, e: Conflicte):
        return JSONResponse(status_code=409, content={"detail": str(e)})

    @app.exception_handler(ValueError)
    async def _valor_invalid(_: Request, e: ValueError):
        return JSONResponse(status_code=422, content={"detail": str(e)})

    return app