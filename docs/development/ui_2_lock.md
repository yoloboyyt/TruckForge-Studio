# TruckForge Studio 2.0 — Official UI Lock

Status: **LOCKED — bindende UI-specificatie**  
Datum: 5 augustus 2026  
Versie: 1.1.0 RC1  
Build: 20260804.5  
Branch: feature/ui-redesign-v2  
Git Commit bij vastlegging: c82a18a  

## Officiële visuele referentie

![TruckForge Studio 2.0 officiële UI-referentie](reference/ui_2_locked_reference.png)

Bestand: `docs/development/reference/ui_2_locked_reference.png`  
SHA-256: `B50AA17A8A02E1CDAD69D2BA951C78B4207E576246DC9902AD575CDC790651C2`

Deze afbeelding is vanaf nu de minimale kwaliteitslat voor de echte TruckForge-editor. Zij is geen pixel-copy-opdracht: technisch betere en gebruiksvriendelijkere oplossingen zijn toegestaan, zolang zij dezelfde of hogere kwaliteit, hiërarchie, rust en workflow opleveren.

## Bindend

- Algemene layout
- Informatiehiërarchie
- Workflow
- Visuele identiteit
- Design language
- Componentplaatsing
- Canvasprioriteit
- Kleurgebruik
- Typografie, na native Windows-validatie
- Iconografiestijl
- Spacing
- Padding
- Marges
- Componenthiërarchie

## Niet bindend

- Exacte pixelwaarden
- Exacte iconenset
- Exacte lettertypevariant
- Interne widgetimplementatie
- Qt-layouttechniek
- Interne componentstructuur

Afwijkingen zijn uitsluitend toegestaan wanneer zij aantoonbaar gebruiksvriendelijker of technisch noodzakelijk zijn, de toegankelijkheid of prestaties verbeteren én de TruckForge-identiteit behouden.

## Bindende ontwerpregels

- Het grote documentcanvas blijft altijd het visuele middelpunt.
- De zwart/gouden TruckForge-identiteit blijft herkenbaar en functioneel toegepast.
- Spacing, typografie, iconografie en componentstates ogen als één commercieel designsysteem.
- De bovenbouw bevat een moderne contexttoolbar en documenttabs.
- De linkerzijde bevat een compacte professionele toolrail.
- De rechterzijde bevat de contextuele Inspector en het LayerPanel.
- De statusbalk presenteert rustige, bruikbare document- en editorstatus.
- Templates zijn direct bereikbaar in de bovenbalk naast Help.
- AI Assistant is geïntegreerd zonder de primaire editorworkflow te domineren.
- Geen onderdeel mag een generieke Qt-uitstraling hebben.

## Verplichte volgorde

1. De native editor groeit visueel en interactioneel naar minimaal deze kwaliteitslat.
2. De echte Windows-versie wordt pixel voor pixel gecontroleerd, inclusief 100%, 125%, 150% en 200% DPI.
3. Alleen na goedkeuring van die native review start de uitgebreide functionele editorreview.

## Acceptatiecriteria

UI 2.0 is pas gereed wanneer de native editor naast de officiële referentie kan worden gelegd en duidelijk dezelfde professionele identiteit uitstraalt. Daarbij worden minimaal canvasdominantie, informatiehiërarchie, uitlijning, spacing, typografie, iconografie, states, paneldesign, contrast, overflow en DPI-gedrag beoordeeld.

Een technisch werkende interface is niet voldoende. De visuele vergelijking en native Windows-review moeten afzonderlijk worden goedgekeurd voordat de UI wordt bevroren.

## Definition of Done

UI 2.0 wordt pas definitief vrijgegeven wanneer:

- De editor visueel overeenkomt met de officiële referentie.
- De volledige workflow overeenkomt.
- Native Windows-validatie is uitgevoerd.
- DPI 100%, 125%, 150% en 200% zijn goedgekeurd.
- Er geen generieke Qt-uitstraling meer zichtbaar is.
- De commerciële eindreview zonder betekenisvolle visuele opmerkingen is afgerond.

Na goedkeuring wordt UI 2.0 bevroren. Vanaf dat moment zijn binnen UI 2.0 uitsluitend bugfixes, toegankelijkheidsverbeteringen en nieuwe editorfunctionaliteit toegestaan. Een nieuw visueel ontwerp valt buiten deze scope en vereist een afzonderlijke UX-versie, bijvoorbeeld UI 3.0.

## Architectuurgrens

De UI-lock verandert niets aan de bevroren editorfundering. StudioShell blijft uitsluitend presentatie; MainWindow/Application Coordinator verbindt gebruikersintenties met de bestaande managers. SelectionManager, TransformManager, HistoryManager, LayerManager, RenderEngine en `apply_transform_state()` blijven de enige waarheid voor editorgedrag.
