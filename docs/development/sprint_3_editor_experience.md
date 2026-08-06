# TruckForge Studio 2.0 — Sprint #3 Editor Experience

Status: in uitvoering  
Startdatum: 5 augustus 2026  
UI-specificatie: [Official UI Lock](ui_2_lock.md)  

## Interaction matrix

| Sectie | Onderdeel | Status | Bewijs / opmerking |
|---|---|---:|---|
| Selectie | Klikselectie | Groen | Vervangt selectie via SelectionManager. |
| Selectie | Ctrl-selectie | Groen | Togglet een laag zonder parallelle selectiestatus. |
| Selectie | Shift-selectie | Groen | Voegt lagen toe aan de bestaande selectie. |
| Selectie | Sleepselectie | Groen | Scene-space marquee selecteert alle doorsneden, bewerkbare lagen. |
| Selectie | Deselecteren | Groen | Lege klik zonder modifier wist de selectie. |
| Selectie | Selectiebox | Groen | Tijdelijke Canvas-presentatie; wordt bij release, refresh en toolwissel verwijderd. |
| Move | Vloeiend slepen | Groen | Bestaande handle-items wijzigen alleen geometrie; geen reallocatie per muispixel. |
| Move | Meerdere lagen | Groen | Alle bewerkbare geselecteerde lagen gebruiken één TransformManager-transactie. |
| Move | Undo | Groen | Eén drag resulteert in één atomair history-command. |
| Move | Lege canvasruimte | Groen | Verplaatst niet langer onbedoeld de actieve laag. |
| Move | Configureerbare snapping | Groen | Canvas configureert grid-, pixel- en Smart Guide-snapping zonder UI-koppeling in de tool. |
| Move | Pixel snapping | Groen | Fractionele scene-posities worden stabiel op hele pixels geplaatst. |
| Move | Shift-constraint | Groen | Dominante X- of Y-as wordt tijdens de drag vastgezet. |
| Move | Escape annuleren | Groen | TransformManager herstelt alle beginstates zonder history-entry. |
| Move | Cursor | Groen | Size-all in rust; closed-hand tijdens actieve drag. |
| Move | Redo | Groen | Dezelfde batch TransformCommand herstelt alle eindstates symmetrisch. |
| Move | Smart Guides | Voorbereid | Configureerbaar snap-contract accepteert toekomstige guide-punten; nog geen guide-rendering. |
| Move | Ctrl-dupliceren | Niet ondersteund | Bewust niet geactiveerd zolang duplicatie geen atomair history-command is. |
| Transform | Alle acht resizehandles | Groen | Hoek- en zijhandles veranderen uitsluitend de bedoelde assen. |
| Transform | Vrij / proportioneel schalen | Groen | Vrij standaard; Shift houdt hoektransforms proportioneel. |
| Transform | Center-pivotrotatie | Groen | Ieder item roteert rond het eigen centrum; de groep rond de selectie-pivot. |
| Transform | Rotatieconstraint | Groen | Shift rondt live af op stappen van 15 graden. |
| Transform | Live preview | Groen | Model, graphics en bestaande handlegeometrie worden direct bijgewerkt. |
| Transform | Escape / Enter | Groen | Escape herstelt alle beginstates; Enter commit één batchcommand. |
| Transform | Multi-layer / history | Groen | Eén atomair command; undo en redo volledig symmetrisch. |
| Clipboard | Ctrl+C / Ctrl+V / Ctrl+X | Groen | Eén centrale ClipboardManager; copy is niet-mutatief, paste/cut zijn atomair. |
| Clipboard | Duplicate / Delete | Groen | Multi-selection batchcommands via dezelfde laagstackpipeline. |
| Clipboard | Paste In Place | Groen | Ctrl+Shift+V behoudt de exacte bronpositie. |
| Clipboard | Multi-layer state | Groen | Transform, opacity, lock, visibility, pixels en logische namen blijven behouden. |
| Clipboard | Selectie na bewerking | Groen | Paste/duplicate selecteren alle nieuwe lagen; undo/redo herstellen selectie symmetrisch. |
| Clipboard | History | Groen | Iedere muterende objectactie is exact één LayerStackCommand. |
| Layer System | Nieuw / duplicate / delete | Groen | Iedere mutatie is één atomair LayerStackCommand. |
| Layer System | Rename / dubbelklik / F2 | Groen | LayerPanel emit intentie; LayerManager valideert en commit. |
| Layer System | Up/down / drag reorder | Groen | Multi-select beweegt als stabiel blok; drag emit alleen volledige stackvolgorde. |
| Layer System | Opacity / blend mode | Groen | Multi-select properties, live render en export voor normal/multiply/screen/overlay. |
| Layer System | Visibility / lock | Groen | Atomair, history-symmetrisch en selectie wordt veilig bijgewerkt. |
| Layer System | Thumbnails / scroll | Groen | Pixmapupdates worden opnieuw gepresenteerd; verticale scrollpositie blijft behouden. |
| Layer System | Keyboard / context | Groen | Pijlnavigatie, Ctrl, Shift, F2, dubbelklik en volledig contextmenu. |
| Layer System | Groups | Voorbereid | `parent_group_id` en `children_of()` vormen de seam; geen groepsfunctionaliteit toegevoegd. |
| Layer workflow | Volledige workflow | Te beoordelen | Nog niet gestart. |
| Keyboard | Volledige shortcutmatrix | Te beoordelen | Nog niet gestart. |
| Canvas | Pan / zoom / fit / center | Te beoordelen | Nog niet gestart. |
| Brush | Preview / cursor / realtime | Te beoordelen | Nog niet gestart. |

## Selectie — afgerond

Screenshot: [Sprint #3 selectiebox](screenshots/sprint_3_selection.png)

Regressies: 16/16 gerichte tests geslaagd; volledige suite 95/95 plus 17/17 subtests geslaagd. Nieuwe regressies: geen.

Opname: niet meegeleverd. De beschikbare geautomatiseerde capture maakt betrouwbare statische screenshots, maar geen representatieve native interactie-opname. Er wordt geen kunstmatige GIF als bewijs gebruikt.

## Move Tool — afgerond

Screenshot: [Sprint #3 Move Tool](screenshots/sprint_3_move_tool.png)

Regressies: 23/23 gerichte tests geslaagd; volledige suite 99/99 plus 17/17 subtests geslaagd. Nieuwe regressies: geen. De stabiliteitsdekking controleert hergebruik van handle-items, multi-layer batchtransforms, één undo, symmetrische redo, Shift-constraint, Escape-cancel en configureerbare snapping.

Opname: niet meegeleverd; de beschikbare capture levert geen representatieve native pointer-timing of framerate op.

## Volgende stap

Clipboard-workflow beoordelen en alleen activeren wanneer copy, cut, paste en history atomair en multi-selection-veilig zijn.

## Transform — afgerond

Screenshot: [Sprint #3 Transform](screenshots/sprint_3_transform.png)

Regressies: 27/27 gerichte tests plus 8/8 handle-subtests geslaagd; volledige suite 103/103 plus 25/25 subtests geslaagd. Nieuwe regressies: geen.

De centrale standaard is center-based transform: lokale objectrotatie en -scaling gebruiken het eigen centrum; multi-layer centers bewegen gezamenlijk rond de selectie-pivot. `apply_transform_state()` blijft de enige model-naar-graphics synchronisatieplaats.

## Clipboard & Object Workflow — afgerond

Screenshot: [Sprint #3 Clipboard](screenshots/sprint_3_clipboard.png)

Regressies: 42/42 gerichte integratietests plus 22/22 subtests geslaagd; volledige suite 108/108 plus 25/25 subtests geslaagd. Nieuwe regressies: geen.

Copy maakt een onafhankelijk, los snapshot en wijzigt het document niet; daarom ontstaat terecht geen history-entry. Paste, Paste In Place, Cut, Duplicate en Delete gebruiken ieder exact één `LayerStackCommand`. Undo en redo herstellen zowel laagvolgorde als selectie. De coordinator rendert alleen opnieuw wanneer zo'n objectcommand dat expliciet vereist.

## Layer System — afgerond

Screenshot: [Sprint #3 Layer System](screenshots/sprint_3_layer_system.png)

Regressies: 50/50 gerichte tests plus 22/22 subtests geslaagd; volledige suite 116/116 plus 25/25 subtests geslaagd. Nieuwe regressies: geen.

`LayerStackCommand` bewaart nu zowel stackvolgorde en selectie als naam, opacity, visibility, lock, blend mode en toekomstige group-parentstatus. LayerPanel muteert geen enkel laagmodel. Blendmodi worden door dezelfde laagstate in canvasrendering, projectserialisatie en export gebruikt.
