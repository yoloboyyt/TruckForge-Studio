# TruckForge Studio — UI 2.0 Commercial Release Review

Versie: 1.1.0 RC1  
Build: 20260804.5  
Branch: feature/ui-redesign-v2  
Git Commit: c82a18a  
Datum: 2026-08-05  

## Conclusie

De UI 2.0 release candidate vormt visueel één herkenbaar TruckForge-designsysteem. Het canvas is dominant, navigatie en gereedschappen zijn rustig gegroepeerd en Inspector, LayerPanel en StatusBar delen dezelfde hiërarchie, spacing, radius, state- en kleurregels. In de gecontroleerde layouts zijn geen betekenisvolle uitlijnings-, overflow- of truncatieproblemen aangetroffen.

De UI wordt pas definitief bevroren na een laatste review op een normale Windows-desktop. De headless Qt-renderer van de testomgeving rastert tekstglyphs als blokjes; daardoor kunnen lettervorm, fontgewicht en tekstbreedte niet eerlijk op basis van deze geautomatiseerde screenshots worden afgetekend.

## Definitieve screenshots

- [1440 × 900](screenshots/ui_2_final_1440x900.png)
- [3840 × 2160](screenshots/ui_2_final_4k.png)
- [125% DPI](screenshots/ui_2_review_dpi_125.png)
- [150% DPI](screenshots/ui_2_review_dpi_150.png)
- [200% DPI](screenshots/ui_2_review_dpi_200.png)

## Commercial design review

| Onderdeel | Beoordeling |
|---|---|
| Layout en hiërarchie | Canvas-first; vaste toolrail links en compacte inspectiezones rechts. |
| Padding, marges en radius | Gemeenschappelijke design tokens; consistente verticale ritmiek en kaartgeometrie. |
| Typografie | Centrale families, maten en gewichten; definitieve glyphreview vereist op Windows. |
| Iconografie | Functionele lijniconen met consistente maatvoering; goud alleen voor actie en selectie. |
| Hover, focus, selected, disabled | Centrale state-regels; selectie blijft direct herkenbaar zonder visuele ruis. |
| Scrollbars en overflow | Geen horizontale overflow in LayerPanel; Inspector blijft bruikbaar bij beperkte hoogte. |
| Contrast en donker thema | Rustige zwart/antracietbasis met leesbare neutrals en functioneel goudaccent. |
| Canvaspresentatie | Afgebakend document, efficiënt checkerboard alleen binnen het canvas en niet in exports. |
| DPI | Layout gecontroleerd op 125%, 150% en 200%; geen afsnijding of paneeloverlap waargenomen. |

## Componentoverzicht

| Component | Visuele functie | Architectuurgrens |
|---|---|---|
| TFPanel / TFCard / TFSection | Gedeelde panelen, kaarten en sectieritme. | Presentatie zonder editorlogica. |
| TFTitle / TFLabel | Vaste teksthiërarchie. | Presentatie zonder modelkennis. |
| TFNumberBox | TruckForge-getalveld met consistente focusstaat. | Geeft alleen gebruikersinvoer door. |
| TFIconButton / TFToolButton | Iconische acties en toolstates. | Emit intenties; voert geen bewerking uit. |
| TFToolbar / TFSeparator | Compacte groepering en visuele scheiding. | Geen tool- of documentlogica. |
| TFDocumentTab | Herkenbare documentcontext. | Geen documentbeheer. |
| TFLayerRow | Thumbnail, naam, metadata, zichtbaarheid, lock en selectie. | Emit visibilityRequested, lockRequested en selected. |
| TFStatusChip | Compacte vaste statusinformatie. | Alleen presentatiegegevens. |
| Inspector / Properties | Betekenisvolle kaarten voor positie, grootte, rotatie en weergave. | Geen transform- of layerbeslissingen. |
| LayerPanel | Verzameling professionele Layer Cards. | Vertaalt UI-intenties; managers blijven eigenaar. |
| StatusBar | Tijdelijke meldingen links, vaste documentstatus rechts. | Geen businesslogica of polling. |
| ToolRail / ContextBar | Gereedschappen en context dicht bij het canvas. | Emit gebruikersintenties. |
| CanvasHost | Documenttabs en canvaspositionering. | Kent niet hoe renderen of zoom werkt. |
| StudioShell | Layout, docks, panelen, toolbar en statusbalk. | Importeert geen backendmodules; vervangbare frontend. |

## Architectuurbeoordeling

De vaste richting blijft: StudioShell → MainWindow/coördinator → managers → modellen → RenderEngine → Canvas. StudioShell bevat geen businesslogica. Managers, HistoryManager, SelectionManager, LayerManager en RenderEngine kennen geen StudioShell of widgets. De dependency-audit controleert deze grenzen en circulaire imports automatisch.

## Bekende beperkingen

- Headless screenshots tonen blokglyphs door ontbrekende/ongeschikte font-rendering in de offscreen Qt-omgeving. Een native Windows-review blijft nodig voor typografie en icon-glyphs.
- Linialen uit de doelmock-up zijn nog niet geïmplementeerd. Dit is nieuwe functionaliteit en viel buiten deze uitsluitend visuele final-review.
- Documenttabs zijn voorbereid als presentatielaag, maar multi-documentbeheer is toekomstig productgedrag.
- Taak- en geheugenzones in de StatusBar verschijnen uitsluitend wanneer echte presentatiedata beschikbaar is; er worden bewust geen placeholders getoond.

