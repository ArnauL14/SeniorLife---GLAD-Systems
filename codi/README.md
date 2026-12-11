# SeniorLife · Prototip de codi (P11)

Mòdul **Monitoratge i alarmes (UC-03)** amb la **configuració de llindars (UC-04, passos 11 i 13)** i interfície web de seguiment.
Python 3.8+ · FastAPI · SQLite · pytest.

## Instal·lació (Windows / PowerShell)

```powershell
cd codi
python -m pip install -r requirements.txt
```

## Executar els tests

```powershell
python -m pytest -v
```

## Executar el servidor i fer la demo

Terminal 1:
```powershell
python -m uvicorn seniorlife.main:app --reload
```
La primera vegada crea `seniorlife.db` amb l'esquema (`sql/schema.sql`) i les dades inventades (`sql/seed.sql`).
Per tornar a començar de zero, atura el servidor i esborra `seniorlife.db`.

* **Mode usuari (web visual):** obre **http://127.0.0.1:8000/** per utilitzar la interfície d'usuari (consultar l'estat del perfil, enviar mesures ràpides o personalitzades, afegir o activar/desactivar llindars, i confirmar o escalar alertes).
* **Documentació tècnica (Swagger):** obre **http://127.0.0.1:8000/docs** (o fes clic al botó `/docs` a dalt a la dreta del mode usuari). Des de `/docs` pots tornar al mode usuari amb el botó **«← Tornar al mode usuari»**.

Terminal 2 (el wearable de la Maria envia mesures normals i fora de llindar):
```powershell
python simulator/wearable_sim.py
```
Els avisos "enviats" (metge, cuidador, 112) apareixen al log de la Terminal 1.

## Endpoints

| Mètode | Ruta | Què fa |
| --- | --- | --- |
| GET | `/` | Interfície web de mode usuari |
| GET | `/docs` | Interfície interactiva Swagger per provar cada endpoint des del navegador |
| POST | `/mesures` | El wearable envia una mesura; si surt de llindar es generen les alertes |
| GET | `/usuaris/{id}/alertes` | Historial d'alertes |
| POST | `/alertes/{id}/confirmacio` | El destinatari confirma l'alerta |
| POST | `/alertes/escalament` | Reenvia les alertes pendents que superen el temps d'espera |
| GET / POST | `/usuaris/{id}/llindars` | Llistar / afegir llindars |
| PATCH | `/llindars/{id}` | Activar / desactivar un llindar |
| POST | `/usuaris/{id}/perfil/validacio` | El metge valida el perfil (passa a ACTIU) |

Usuaris del seed: `MSOLER01` (Maria, perfil actiu, dispositiu `SLW-20931`) i `JPUIG02` (Josep, perfil pendent).

## Funció de cada fitxer i mòdul

* **`requirements.txt`**: Dependències del projecte (`fastapi`, `uvicorn`, `httpx`, `pytest`).
* **`pytest.ini`**: Configuració de `pytest` (`pythonpath = .` i `testpaths = tests`).
* **`seniorlife/__init__.py`**: Marca el directori `seniorlife` com a paquet de Python.
* **`seniorlife/main.py`**: Punt d'entrada per a Uvicorn; configura el logging i crea l'instància de l'aplicació amb `crear_app()`.
* **`seniorlife/app.py`**: Composició de l'aplicació i injecció de dependències. Inicialitza la BD, connecta repositoris, serveis i controladors, serveix la web a `/`, personalitza `/docs` amb el botó de retorn al mode usuari i mapeja `NoTrobat` (404), `Conflicte` (409) i `ValueError` (422).
* **`seniorlife/web_ui.py`**: Conté l'HTML, CSS i JavaScript de la interfície web d'usuari (mode usuari, simulació ràpida, gestió de llindars i alertes).
* **`seniorlife/config.py`**: Singleton (`Config.instance()`) amb la configuració de l'entorn (`SENIORLIFE_DB` i `SENIORLIFE_MINUTS_ESCALAT`, per defecte `15`).
* **`seniorlife/db.py`**: Singleton (`Database.instance()`) que gestiona la connexió a SQLite (`PRAGMA foreign_keys = ON`) i carrega `schema.sql` i `seed.sql` quan la base de dades és buida.
* **`seniorlife/errors.py`**: Excepcions del domini (`ErrorDomini`, `NoTrobat`, `Conflicte`, `PerfilNoActiu`).
* **`seniorlife/models/`**: Classes del domini (Pregunta 9): `Mesura`, `Llindar`, `Alerta` i subclasses (`AlertaServeisUrgencia`, `AlertaPersonalMedic`, `AlertaCuidador`) i `NivellRisc`.
* **`seniorlife/factories/alerta_factory.py`**: Patró Factory (`AlertaFactory`) que genera les alertes corresponents segons el nivell de risc i els contactes de l'usuari.
* **`seniorlife/notifications/base.py` i `fake.py**`: Contracte `Notificador` (patró Observer) i implementació simulada (`NotificadorFake`) que escriu els avisos al log.
* **`seniorlife/repositories/interfaces.py` i `sqlite_repositories.py**`: Contractes dels repositoris i implementacions amb SQLite on es concentra tot l'accés a dades.
* **`seniorlife/services/monitoratge_service.py`**: Lògica d'UC-03 (`MonitoratgeService`): valida el dispositiu i el perfil actiu, desa mesures, avalua llindars, genera i notifica alertes, confirma i escala alertes pendents.
* **`seniorlife/services/perfil_service.py`**: Lògica d'UC-04 (`PerfilService`): llistar i afegir llindars, activar o desactivar llindars i validar el perfil mèdic (`ACTIU`).
* **`seniorlife/controllers/monitoratge_controller.py`, `perfil_controller.py` i `serialitzadors.py**`: Rutes HTTP (MVC) i conversió d'entitats del domini a JSON.
* **`sql/schema.sql` i `sql/seed.sql**`: Esquema relacional de la base de dades i dades inicials de prova (`MSOLER01`, `JPUIG02`, `SLW-20931`, Dr. Pascual Peña i Antonio Garcia).
* **`simulator/wearable_sim.py`**: Simulador del *wearable* que envia mesures normals, d'alerta mitjana i d'emergència a `POST /mesures`.
* **`tests/conftest.py`, `tests/unit/` i `tests/integration/**`: Suite de proves unitàries i d'integració executades amb `pytest`.

## Estructura

```
seniorlife/
  models/          Classes del domini (P9): Mesura, Llindar, Alerta i subclasses, NivellRisc
  factories/       AlertaFactory (patró Factory)
  notifications/   Contracte Notificador + implementació simulada (patró Observer)
  repositories/    Interfícies (contractes) + implementacions SQLite: tot el SQL és aquí
  services/        Lògica de negoci: MonitoratgeService (UC-03), PerfilService (UC-04)
  controllers/     Rutes HTTP: reben, deleguen al servei i responen (MVC)
  config.py, db.py Singletons
  web_ui.py        Interfície web de mode usuari (/)
  app.py           Composició de l'aplicació (injecció de dependències)
sql/               schema.sql + seed.sql
simulator/         wearable_sim.py
tests/unit/        Models, factory, singletons
tests/integration/ Repositoris i API completa

```

Contractes i patrons: vegeu `docs/P11_Contractes_i_Patrons.md`.
