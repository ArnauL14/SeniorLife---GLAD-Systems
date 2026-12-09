# SeniorLife · Prototip de codi (P11)

Mòdul **Monitoratge i alarmes (UC-03)** amb la **configuració de llindars (UC-04, passos 11 i 13)**.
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

Cal obrir **http://127.0.0.1:8000/docs**: és la interfície interactiva on es pot provar cada endpoint des del navegador.

Terminal 2 (el wearable de la Maria envia mesures normals i fora de llindar):
```powershell
python simulator/wearable_sim.py
```
Els avisos "enviats" (metge, cuidador, 112) apareixen al log de la Terminal 1.

## Endpoints

| Mètode | Ruta | Què fa |
|---|---|---|
| POST | `/mesures` | El wearable envia una mesura; si surt de llindar es generen les alertes |
| GET | `/usuaris/{id}/alertes` | Historial d'alertes |
| POST | `/alertes/{id}/confirmacio` | El destinatari confirma l'alerta |
| POST | `/alertes/escalament` | Reenvia les alertes pendents que superen el temps d'espera |
| GET / POST | `/usuaris/{id}/llindars` | Llistar / afegir llindars |
| PATCH | `/llindars/{id}` | Activar / desactivar un llindar |
| POST | `/usuaris/{id}/perfil/validacio` | El metge valida el perfil (passa a ACTIU) |

Usuaris del seed: `MSOLER01` (Maria, perfil actiu, dispositiu `SLW-20931`) i `JPUIG02` (Josep, perfil pendent).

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
  app.py           Composició de l'aplicació (injecció de dependències)
sql/               schema.sql + seed.sql
simulator/         wearable_sim.py
tests/unit/        Models, factory, singletons
tests/integration/ Repositoris i API completa
```

Contractes i patrons: vegeu `docs/P11_Contractes_i_Patrons.md`.
