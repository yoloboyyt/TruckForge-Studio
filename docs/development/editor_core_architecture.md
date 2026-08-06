# TruckForge Studio — Editor Core Architecture

Datum: 5 augustus 2026  
Status: Sprint #1 voltooid  
Toepassing: verplichte referentie voor toekomstige editorontwikkeling

## Architecturale standaard

### Selectie

`SelectionManager` is de enige bron van waarheid. De editor is ontworpen rond
`selection`/`selected_layers()`; `active_layer` is uitsluitend het actieve lid
binnen die verzameling. Canvas en LayerPanel projecteren dezelfde selectie en
beheren geen eigen concurrerende selectiestatus.

### Transform

`TransformManager` is de enige interactieve transformpipeline. Move, scale en
rotate openen een transactie voor alle bewerkbare geselecteerde lagen, werken
via `TransformState`, en committen de volledige groep atomair. Ook compatibele
laagmethoden synchroniseren via `apply_transform_state`; parallelle legacy
transformcontrollers maken geen deel meer uit van de actieve code.

### Synchronisatie

`apply_transform_state` is het centrale model-naar-graphics synchronisatiepunt
voor positie, rotatie en schaal. `RenderEngine` bouwt graphics-items uitsluitend
opnieuw op vanuit de laagdata. Voor verwijdering of `scene.clear()` wordt
`layer.graphics_item` losgekoppeld. `HandleManager` accepteert alleen nog levende,
aan de huidige scene gekoppelde items en berekent bij multi-select één gezamenlijke
bounding box.

### Redraw

Structurele wijzigingen lopen via `Canvas.refresh()` naar `RenderEngine` en
daarna naar `Canvas.update_handles()`. Interactieve transforms wijzigen via de
transformpipeline model en item tegelijk en vragen vervolgens één handle-update
en viewport-redraw aan. Selectiewijzigingen activeren dezelfde handle-update via
één `selectionChanged`-signaal; dubbele handmatige dispatch is verwijderd.

### Undo/redo

`HistoryManager` is de enige undo/redo-stack. Transforms leveren één
`TransformCommand` per gebruikershandeling, ook voor meerdere lagen. Paint,
eraser en fill leveren een `PixelCommand`. Undo en redo herstellen via dezelfde
centrale synchronisatiecode als de oorspronkelijke bewerking.

## Verplichte invarianten

- Tools lezen standaard alle geselecteerde lagen, niet alleen de actieve laag.
- Een toolwissel deactiveert de vorige tool en annuleert een onafgemaakte transform.
- Geen tool schrijft rechtstreeks onafhankelijke transformlogica naar een item.
- Een verwijderd graphics-item blijft nooit als geldige laagreferentie bestaan.
- Eén gebruikershandeling produceert maximaal één atomair history-command.
- Nieuwe editorcode moet deze vijf bronnen van waarheid hergebruiken en mag geen
  parallelle selectie-, transform-, synchronisatie-, redraw- of undo-state maken.
- De UI-afhankelijkheid loopt uitsluitend van `StudioShell` via de
  applicatiecoördinator naar managers, model, RenderEngine en Canvas. Geen backend-
  of managermodule importeert of kent `StudioShell`; StudioShell importeert geen
  editorbackend en weet nooit hoe een gebruikersintentie wordt uitgevoerd.

## Validatie Sprint #1

- Gerichte editor- en lifecycle-regressies: 17 geslaagd.
- Volledige pytest-suite: 80 geslaagd, 3 subtests geslaagd.
- Mislukt: 0.
- Nieuwe regressies: 0.
- Volledige testduur: 10,65 seconden.
- `git diff --check`: geslaagd; uitsluitend bestaande CRLF-waarschuwingen.
