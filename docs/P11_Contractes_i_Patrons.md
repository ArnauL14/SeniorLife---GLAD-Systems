# Pregunta 11 · Contractes, patrons de disseny i decisions

**Abast del prototip:** UC-03 *Monitoritzar constants vitals i generar alarmes* (DCUS, activitat, seqüència i
model de domini de la P9) i els passos 11 i 13 d'UC-04 *Completar el registre mèdic* (configuració de llindars i
validació del perfil). El codi és a `codi/`.

## 1. Arquitectura

```
Vista (web_ui.py / Swagger) ─► HTTP ─► Controller ─► Service ─► Repository (interfície) ─► SQLite
                          │
                          ├─► AlertaFactory
                          └─► Notificador (interfície) ─► [observadors]             
Model: classes del domini (P9), sense cap dependència de BD ni web
```

| Capa | Responsabilitat | Pot dependre de |
|---|---|---|
| Vista | Interfície web d'usuari (`web_ui.py` a `/`) i documentació interactiva (`/docs`) | API HTTP |
| Model | Regles del domini i restriccions d'integritat de la P9 | res |
| Repository | Accés a dades (tot el SQL) | Model |
| Service | Orquestra un cas d'ús | Model, interfícies |
| Controller | Tradueix HTTP ↔ crides al servei | Service |

## 2. Contractes (interfícies)

| Contracte | Mètodes | Implementació |
|---|---|---|
| `PerfilRepository` | `estat`, `contactes`, `activar` | `SqlitePerfilRepository` |
| `DispositiuRepository` | `usuari_de`, `monitoritza` | `SqliteDispositiuRepository` |
| `LlindarRepository` | `desar`, `actius`, `de_usuari`, `canviar_actiu` | `SqliteLlindarRepository` |
| `MesuraRepository` | `desar`, `obtenir` | `SqliteMesuraRepository` |
| `AlertaRepository` | `desar`, `per_id`, `de_usuari`, `pendents`, `actualitzar_estat` | `SqliteAlertaRepository` |
| `Notificador` | `notificar(alerta)` | `NotificadorFake` (en producció: SMS, trucada automàtica, push) |

Són classes abstractes (`ABC`). Els serveis només coneixen les interfícies (principi d'inversió de dependències).

## 3. Patrons de disseny

| Patró | On | Per què |
|---|---|---|
| **MVC / capes** | `web_ui.py`, `controllers/`, `services/`, `models/` | Separar vista, HTTP, lògica i dades; es pot testejar cada capa per separat |
| **Factory** | `AlertaFactory` | Decideix quines alertes es creen (metge, cuidador, 112) i amb quines dades segons el risc; reflecteix la generalització `{disjoint, complete}` de la P9 |
| **Singleton** | `Config`, `Database` | Una sola configuració i una sola connexió compartides |
| **Observer** | `Notificador` | El servei avisa tots els notificadors registrats sense saber com envien |
| **Repository** | `repositories/` | Aïlla el SQL; canviar de SGBD només demana una implementació nova |
| **Injecció de dependències** | `app.py`, constructors dels serveis | Els tests substitueixen el rellotge, la BD i els notificadors |

## 4. Traça cap a la documentació anterior

| Element de la P5-P9 | Codi |
|---|---|
| DCUS UC-03, passos 1-2 | `MonitoratgeService.processar_mesura` (desa i compara) |
| Pas 3 i escenari 3a (risc alt) | `Llindar.risc_per_mesura`, `AlertaFactory.crear_alertes` |
| Pas 4 (clau 24 h, instruccions) | `AlertaPersonalMedic.data_caducitat_clau`, `AlertaCuidador` |
| Pas 5 i escenari 5a | `confirmar_alerta`, `escalar_pendents` |
| Precondició d'UC-03 | `PerfilNoActiu` si el perfil no és ACTIU |
| UC-04 pas 11 | `PerfilService.afegir_llindar` |
| UC-04 pas 13-14 | `PerfilService.validar_perfil` |
| Restriccions textuals de la P9 | Constructors de `Alerta*`, `Llindar`, `Mesura` i `CHECK` de `schema.sql` |
| NF003 (desactivar funcionalitats) | `PATCH /llindars/{id}` amb `actiu=false` |
| DataLegacy (P8) | `Mesura.data_legacy()` |
| Consulta d'estat del perfil mèdic (UC-04) | `GET /usuaris/{id}/perfil` (`PerfilService.estat_perfil`) |

## 5. Decisions i simplificacions

- **Diversos llindars per constant.** Un llindar té un sol nivell de risc; per modelar «mitjà fora de 50-110, alt
  fora de 40-140» hi ha dos llindars. Si se'n superen diversos, mana el de risc més alt.
- **Escalat simplificat.** Una alerta pendent massa temps es reenvia i queda `ESCALADA`; no es modela la cadena
  de «següent contacte».
- **Ambulància.** Tot risc ALT marca `necessita_ambulancia = True`.
- **Notificacions simulades.** `NotificadorFake` escriu al log; no hi ha trucades ni SMS reals.
- **Dates.** A la BD i a l'API s'usa ISO 8601 amb zona horària; `data_legacy()` genera el format de la P8.
- **Un sol cuidador per usuari** a l'hora d'avisar (el primer registrat).
- **Sense autenticació.** Fora de l'abast del prototip; en producció caldria autenticar metges, cuidadors i
  dispositius, i verificar la clau d'accés temporal de 24 h.
- **Vista.** S'ha implementat una interfície web lleugera en mode usuari (`seniorlife/web_ui.py`, accessible a `/`) alineada amb els wireframes (P10) per consultar l'estat del perfil mèdic, simular mesures, gestionar llindars i confirmar o escalar alertes. A més, es manté la interfície tècnica `/docs` (Swagger UI) amb un botó de retorn directe al mode usuari, juntament amb el simulador de *wearable* per a la demo.
