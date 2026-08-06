# TruckForge Studio — Tool Matrix

RC Sprint #1 controleert één lifecycle: toolbar → ToolManager → cursor → canvas-event → selectie/transform → history → redraw.

| Tool | Activatie | Deactivatie | Cursor | Shortcut | Selectie/transform | Undo |
|---|---|---|---|---|---|---|
| Asset Browser | Paneelactie | N.v.t. | N.v.t. | Ctrl+Shift+A | Geen editortool | N.v.t. |
| Selection | ToolManager | Vorige tool eerst uit | Arrow | V | Single, Ctrl-toggle, multi | N.v.t. |
| Move | ToolManager | Transactie geannuleerd | Size All | M | Alle geselecteerde lagen | Eén groepscommand |
| Scale | Handle-routing | Transactie geannuleerd | Handle-afhankelijk | S | Alle geselecteerde lagen | Eén groepscommand |
| Rotate | Handle-routing | Transactie geannuleerd | Cross | R | Alle geselecteerde lagen | Eén groepscommand |
| Paint | ToolManager | Stroke-state gewist | Cross | B | Actieve pixellaag | Eén pixelcommand |
| Fill | ToolManager | Stateless | Pointing Hand | F | Aaneengesloten RGBA-regio | Eén pixelcommand |
| Eraser | ToolManager | Stroke-state gewist | Cross | E | Actieve pixellaag | Eén pixelcommand |
| Open | Bestandsactie | N.v.t. | N.v.t. | Ctrl+O via menu | Nieuwe laag | N.v.t. |
| Save | Bestandsactie | N.v.t. | N.v.t. | Ctrl+S via menu | Project | N.v.t. |
| AI Builder | Paneelactie | N.v.t. | N.v.t. | Ctrl+Alt+A | Geen editortool | N.v.t. |

Open en Save registreren bewust geen tweede toolbar-`QShortcut`; hun bestaande menuacties zijn de enige shortcut-owner.
