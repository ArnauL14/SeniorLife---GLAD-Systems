# SeniorLife – GLAD Systems

Projecte final de semestre de l'assignatura **Enginyeria del Programari** (UAB, curs 2026-2027).
Professorat: Joan Protasio Ramírez i Marc Castelló Torrellas.

**SeniorLife** és una plataforma per combatre la soledat no desitjada de les persones grans (més de 70 anys) que viuen soles. Combina:

- **Part social:** videoconferències, missatgeria (text, imatges i veu) i grups d'interès amb familiars, amics i voluntaris.
- **Part de salut:** seguiment no intrusiu de constants vitals amb dispositius *wearables*, perfil mèdic validat per personal sanitari, recordatoris de medicació i alarmes al personal mèdic, als familiars i als serveis d'emergència.
- **Privacitat i accessibilitat:** compliment del RGPD, consentiment explícit, control de qui monitoritza l'usuari i pautes WCAG.

## Equip

| Integrant | Rol |
|---|---|
| Arnau López Lozano | Scrum Master i comunicació amb el client |
| Laura Buide Castelló | Analista de requisits |
| David León Senso | Disseny i modelatge UML |
| Gloria Garcia Capdevila | Documentació i control de qualitat (QA) |

Treballem amb **Scrum** en dos sprints, i fem el seguiment de les tasques al tauler de Trello.

## Enllaços

- **Tauler de Trello:** https://trello.com/b/WG0FXXZb/seniorlife-ep-2026-2027-glad-systems
- **Memòria del projecte:** la versió de treball és un document compartit amb el professorat; la darrera versió exportada és a `docs/`.

## Estructura del repositori

```
docs/
  SeniorLife_Memoria_GLAD_Systems.pdf       Memòria completa (P1–P9)
  SeniorLife_Document_de_Requisits.pdf      Només els requisits (P1–P3)
  P11_Contractes_i_Patrons.md               Contractes, patrons de disseny i decisions (P11)
codi/                                       Prototip funcional (P11): API FastAPI, interfície web, simulador i tests (vegeu codi/README.md)
diagrames/
  01_casos_us/           Diagrames de casos d'ús (Pregunta 5) + fitxer editable .drawio
  02_activitat/          Diagrames d'activitat (Pregunta 6)
  03_sequencia/          Diagrames de seqüència (Pregunta 7)
  04_classes/            Diagrames de classes del model del domini (Preguntes 8 i 9)
wireframes/              Wireframes de la Pregunta 10 (draw.io): mapa de navegació + 7 pantalles en imatge (PNG/JPG) i el fitxer editable .drawio
actes/                   Actes de reunions: decisions i modificacions
```
## Com executar l'aplicació

Per executar l'aplicació, introdueix les ordres següents a la terminal:

```bash
cd codi
python -m pip install -r requirements.txt
python -m uvicorn seniorlife.main:app --reload
```

Un cop en marxa, pots obrir http://127.0.0.1:8000/ al navegador (més informació a `codi/README.md`).

## Entregues i estat

| Sprint | Data | Contingut | Estat |
|---|---|---|---|
| Sprint 1 | 04/12/2026 | P1–P3 Requisits, conflictes i dependències | Fet |
| | | P4–P5 Casos d'ús i especificacions DCUS | Fet |
| | | P6 Diagrames d'activitat | Fet |
| | | P7 Diagrames de seqüència | Fet |
| | | P8–P9 Models del domini (diagrames de classes) | Fet |
| Sprint 2 | 18/12/2026 | P10 Wireframes (opcional) | Fet |
| | | P11 Prototip de codi (opcional) | Fet (pendent de revisió) |
| | | Memòria final i demostració | Pendent |

## Casos d'ús desenvolupats

| ID | Cas d'ús | Diagrames |
|---|---|---|
| UC-01 | Enviar missatge instantani | Casos d'ús |
| UC-02 | Modificar posologia i validar alertes de medicació | Casos d'ús |
| UC-03 | Monitoritzar constants vitals i generar alarmes | Casos d'ús, activitat i seqüència |
| UC-04 | Completar el registre mèdic | Casos d'ús, activitat i seqüència |
