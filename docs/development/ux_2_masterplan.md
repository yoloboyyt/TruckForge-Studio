# TruckForge Studio — UX 2.0 Masterplan

Status: goedgekeurd en bevroren — implementatie gefaseerd gestart  
Datum: 5 augustus 2026  
Referentie: Sprint #1 Editor Core Architecture

> **UI Lock:** [TruckForge Studio 2.0 — Official UI Lock](ui_2_lock.md) is de
> bindende visuele acceptatiespecificatie. Bij een visueel conflict heeft de UI
> Lock voorrang; de architectuurregels uit dit masterplan blijven ongewijzigd.

## 1. UX Design Principles

Deze tien ontwerpwetten hebben voorrang bij iedere UX-beslissing:

1. **Context First** — toon alleen bediening die betekenis heeft voor de huidige
   taak, tool en selectie.
2. **Canvas First** — het ontwerp blijft centraal; panelen, instellingen en AI
   ondersteunen het canvas en vervangen of verdringen het nooit.
3. **Progressive Disclosure** — basisacties zijn direct zichtbaar; geavanceerde
   mogelijkheden verschijnen pas wanneer de gebruiker of context erom vraagt.
4. **One Clear Way** — iedere hoofdhandeling heeft één herkenbare primaire route;
   alternatieve menu- en toetsenbordroutes voeren exact hetzelfde commando uit.
5. **Immediate Feedback** — iedere invoer krijgt binnen circa 100 ms een zichtbare
   reactie; langere taken tonen status en voortgang.
6. **Non-destructive Editing** — gebruikershandelingen zijn voorspelbaar,
   omkeerbaar via history en overschrijven nooit stilzwijgend bestaand werk.
7. **Discoverability** — een kernfunctie moet binnen tien seconden vindbaar zijn.
   Zo niet, dan verandert de interface en niet de handleiding.
8. **Consistency** — terminologie, iconen, plaatsing, shortcuts en interacties
   betekenen overal hetzelfde en gebruiken dezelfde onderliggende commando's.
9. **Accessibility** — kernfuncties zijn met muis én toetsenbord bereikbaar;
   focus, status en betekenis zijn nooit uitsluitend van kleur afhankelijk.
10. **AI Assists, User Decides** — AI adviseert en toont eerst een preview; alleen
    een expliciete gebruikersactie wijzigt het document.

De primaire persona is geen softwareontwikkelaar, maar iemand die een vrachtwagen
wil ontwerpen. Technische termen worden alleen getoond wanneer zij nodig zijn om
een bewuste ontwerp- of exportkeuze te maken.

### Beslisfilter voor elke nieuwe functie

Voordat een toekomstige functie een zichtbare plek krijgt, worden in volgorde vier
vragen beantwoord:

1. Is deze functie relevant voor de huidige taak of selectie?
2. Moet zij tijdens het werken permanent zichtbaar zijn?
3. Kan zij logisch onder een bestaand menu, contextmenu of propertiescontext vallen?
4. Kan een beginner de primaire workflow blijven uitvoeren zonder haar te begrijpen?

Alleen functies waarvoor vraag 2 aantoonbaar “ja” is, krijgen permanente
schermruimte. Dit voorkomt dat productgroei automatisch visuele drukte veroorzaakt.

## 2. Wireframe hoofdvenster

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│ Bestand  Bewerken  Afbeelding  Lagen  AI  Weergave  Help                  │
├──────┬───────────────────────────────────────────────────────┬──────────────┤
│      │ Document: Naamloos                                  │ Eigenschappen│
│  ↔   ├───────────────────────────────────────────────────────┤              │
│  ⬚   │                                                       │ [context]    │
│  ✎   │                                                       │              │
│  ◇   │                    CANVAS                             ├──────────────┤
│  ▨   │               circa 70% venster                      │ Lagen        │
│  T   │                                                       │              │
│  ○   │                                                       │ [thumbnail] │
│  ◇   │                                                       │ [thumbnail] │
│  🔍  │                                                       │              │
│  ✋  │                                                       │  +  −  ⧉    │
├──────┤                                                       └──────────────┤
│Kleur │                                                                        │
│●  ●  │                                                                        │
├──────┴────────────────────────────────────────────────────────────────────────┤
│ Selecteren | 100% | 4096 × 4096 | X: 0 Y: 0 | Klaar                        │
└─────────────────────────────────────────────────────────────────────────────┘
```

Indeling:

- Links: smalle verticale toolrail van circa 56 px.
- Linksonder: compacte primaire/secundaire kleuren en penseelgrootte.
- Midden: canvas/documentgebied met minimaal 70% van de bruikbare breedte.
- Rechtsboven: contextafhankelijke eigenschappen.
- Rechtsonder: laagstapel, standaard groter dan eigenschappen.
- Onder: statusbalk voor actieve tool, zoom, canvasmaat, cursorpositie en feedback.
- AI opent als inklapbaar rechter zijpaneel en vervangt het canvas nooit.

## 3. Wireframe toolbar

```text
┌────────┐
│ ↔ Move │  M
│ ⬚ Sel. │  V
├────────┤
│ ✎ Brush│  B
│ ◇ Gum  │  E
│ ▨ Fill │  F
│ ⊙ Pipet│  I
├────────┤
│ T Tekst│  T
│ ◇ Vorm │  U
├────────┤
│ 🔍 Zoom│  Z
│ ✋ Hand│  H
└────────┘
```

Gedrag:

- Eén tool is duidelijk actief via achtergrond, accentlijn, icon state en tooltip.
- Hover toont naam, doel en sneltoets; de statusbalk herhaalt een korte uitleg.
- Scale en Rotate zijn geen concurrerende permanente hoofdtools: zij blijven
  beschikbaar via selectiehandles, contextacties en relevante menucommando's.
- Openen, opslaan, exporteren, Asset Browser en AI staan niet tussen tekentools;
  zij verhuizen naar menu/command bar of zijpaneel.
- Color Picker, Text, Shapes en Hand worden pas actief aangeboden wanneer hun
  bestaande gedrag productierijp is. Tot die tijd verschijnen zij niet als
  schijnbaar werkende knop.

## 4. Wireframe Layer Panel

```text
┌──────────────────────────────┐
│ Lagen                    ⋮   │
├──────────────────────────────┤
│ 👁 🔓 [ 72×54 ] Laag 3      │ ← actieve laag/accent
│         Dekking 100%         │
├──────────────────────────────┤
│ 👁 🔒 [ 72×54 ] UV-template │
│         Dekking 72%          │
├──────────────────────────────┤
│ 👁 🔓 [ 72×54 ] Achtergrond │
│         Dekking 100%         │
├──────────────────────────────┤
│  ＋   −   ⧉   ↑   ↓          │
└──────────────────────────────┘
```

Interacties:

- Klik selecteert; Ctrl+klik en Shift+klik gebruiken de bestaande multi-selectie.
- Dubbelklik op de naam start inline hernoemen.
- Visibility en lock hebben afzonderlijke, direct bedienbare iconen.
- Opacity is zichtbaar als tekst en bewerkbaar vanuit eigenschappen/contextmenu.
- Rechtsklik biedt: hernoemen, dupliceren, visibility, lock, omhoog/omlaag en
  verwijderen.
- Drag-and-drop wijzigt uitsluitend de volgorde via één bestaand/uit te breiden
  LayerManager-commando; de UI muteert nooit zelf de projectlijst.
- Groepen, maskers en blend modes krijgen nu alleen extensiepunten, geen lege UI.

## 5. Wireframe Properties

```text
┌──────────────────────────────┐
│ Eigenschappen                │
├──────────────────────────────┤
│ Context: Move                │
│ X          [  120.0 ] px     │
│ Y          [   48.0 ] px     │
│                              │
│ Laag                         │
│ Dekking    [ 100 ] %         │
│ Zichtbaar  [✓]               │
│ Vergrendeld[ ]               │
└──────────────────────────────┘
```

Contextmatrix:

| Context | Primaire velden | Secundaire laagvelden |
|---|---|---|
| Geen selectie | Korte instructie | Geen |
| Move | X, Y | opacity, visible, locked |
| Rotate | rotation | opacity, visible, locked |
| Scale | width, height, aspect lock | opacity, visible, locked |
| Brush | size, opacity, hardness | actieve laagnaam |
| Eraser | size, opacity, hardness | actieve laagnaam |
| Fill | tolerance, contiguous | actieve laagnaam |
| Meerdere lagen | gezamenlijke bounds/positie waar eenduidig | mixed-state controls |

Waarden uit dit paneel mogen transforms uitsluitend als transacties aan de
bestaande TransformManager aanbieden. Het paneel houdt geen eigen modelstate bij.

## 6. Wireframe AI-paneel

```text
┌──────────────────────────────┐
│ AI-assistent             ×   │
├──────────────────────────────┤
│ Wat wil je ontwerpen?        │
│ [__________________________] │
│ [__________________________] │
│                              │
│ Stijl                        │
│ [ Strak ▼ ]                  │
│                              │
│ Toepassen op                 │
│ (•) Nieuwe laag              │
│ ( ) Geselecteerd gebied      │
│                              │
│ [ Voorbeeld genereren ]      │
├──────────────────────────────┤
│ Voorbeeld                    │
│ [                          ] │
│ [ Als nieuwe laag plaatsen ] │
├──────────────────────────────┤
│ Geavanceerd ▸                │
└──────────────────────────────┘
```

- De standaardroute vraagt ontwerpkeuzes, geen modelterminologie.
- Provider, seed, steps, CFG en negatieve prompt staan ingeklapt onder
  “Geavanceerd”.
- Resultaten komen altijd als expliciete preview; plaatsing maakt via de normale
  layerpipeline een nieuwe laag.
- Sluiten van AI verandert selectie, actieve tool of canvas niet.

## 7. Workflowdiagram

```text
TruckForge starten
        │
        ▼
Directe editor + leeg transparant document
        │
        ├── Afbeelding slepen/openen ──► afbeeldingslaag ──┐
        │                                                   │
        ├── Nieuwe Truck Skin ─► voertuig/template kiezen ─┤
        │                                                   ▼
        └── Nieuwe lege laag ─────────────────────────► Bewerken
                                                            │
                              ┌─────────────────────────────┤
                              ▼                             ▼
                         Tekenen/transformeren          AI optioneel
                              │                             │
                              └──────────────┬──────────────┘
                                             ▼
                                      Opslaan/exporteren
```

Leeg document betekent een regulier tijdelijk editorproject met canvasmaat en
één transparante rasterlaag. Het ProjectManager-contract blijft dus bestaan;
alleen de verplichte wizard verdwijnt uit de startflow.

## 8. Navigatiestructuur

```text
Bestand
├─ Nieuw leeg document
├─ Nieuwe Truck Skin…
├─ Open project…
├─ Afbeelding als laag…
├─ Template openen/importeren…
├─ Opslaan / Opslaan als…
└─ Exporteren

Bewerken
├─ Undo / Redo
├─ Knippen / Kopiëren / Plakken
└─ Voorkeuren

Afbeelding
├─ Canvasgrootte
├─ Afbeeldingsgrootte
├─ Spiegelen
└─ Roteren

Lagen
├─ Nieuwe laag / Dupliceren / Verwijderen
├─ Hernoemen
├─ Omhoog / Omlaag
├─ Zichtbaarheid / Vergrendeling
└─ Transformeren

AI
└─ AI-assistent tonen/verbergen

Weergave
├─ Zoom / Passend / 100%
├─ UV-overlay
├─ Checkerboard / achtergrond
└─ Panelen tonen/verbergen

Help
├─ Snel starten
├─ Diagnostiek (RC-mode)
└─ Over TruckForge Studio
```

## 9. Motivatie per hoofdkeuze

- **Direct openen in editor:** verwijdert de grootste drempel en maakt tekenen of
  importeren onmiddellijk mogelijk. Truck-specifieke configuratie blijft een
  bewuste taak vanuit Bestand.
- **Verticale toolrail:** geeft het canvas meer verticale ruimte en scheidt
  gereedschap van documentcommando's.
- **Canvas centraal:** beeldbewerking is de hoofdtaak; panelen ondersteunen deze
  taak en mogen haar niet verdringen.
- **Properties boven Layers:** korte contextinstellingen blijven dichtbij; de
  laagstapel krijgt de meeste verticale groeiruimte.
- **Kleuren linksonder:** permanent vindbaar tijdens tekenen zonder het brede
  rechter inspectorgebied te belasten.
- **AI als hulpmiddel:** voorkomt dat generatie de normale editorworkflow en
  handmatige controle overschrijft.
- **Geen lege toekomstige knoppen:** zichtbare bediening schept een verwachting
  van betrouwbaar gedrag. Niet-productierijpe functies blijven verborgen.
- **Bestaande core als contract:** UX stuurt intenties naar de bestaande managers;
  zij dupliceert nooit selectie-, transform-, render- of historylogica.

## 10. User journeys

### Journey A — Eerste keer TruckForge openen

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | Direct de editor met een leeg transparant canvas | “Ik kan meteen beginnen.” | Bekijkt toolbar en canvas | Geen wizard of configuratiedrempel |
| 2 | Korte canvas-hint: “Sleep een afbeelding hierheen of begin met tekenen” | “Dit zijn mijn twee snelste routes.” | Kiest een route | De volgende handeling is vanzelfsprekend |
| 3 | Links herkenbare tools, rechts één lege laag | “Mijn document bestaat al en deze laag is actief.” | Klikt Brush | Brush wordt duidelijk actief |
| 4 | Kleuren en relevante penseelinstellingen | “Hier kies ik kleur en grootte.” | Tekent op het canvas | Eerste bewerking verschijnt en kan ongedaan worden gemaakt |
| 5 | Statusbalk meldt de handeling en zoom | “Het programma heeft mijn actie begrepen.” | Gaat verder of gebruikt Undo | Gebruiker heeft zonder uitleg de basisworkflow geleerd |

Succescriterium: binnen 30 seconden kan een nieuwe gebruiker een zichtbare
bewerking maken en deze ongedaan maken.

### Journey B — Nieuwe ETS2-skin maken

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | Editor met menu **Bestand** | “Een trucksproject begin ik hier.” | Kiest **Nieuwe Truck Skin…** | Compacte voertuig/templatekeuze opent |
| 2 | Zoekbaar voertuigoverzicht met ETS2 actief | “Ik hoef alleen mijn truck te kiezen.” | Selecteert truck en configuratie | Geldige UV-template en canvasmaat worden vooraf getoond |
| 3 | Primaire knop **Skin maken** | “TruckForge regelt de technische basis.” | Bevestigt | Huidig leeg document wordt veilig vervangen of eerst opgeslagen |
| 4 | Canvas met achtergrond, UV-template en paintlaag | “Ik kan nu binnen de UV tekenen.” | Selecteert paintlaag en gereedschap | Template blijft zichtbaar en vergrendeld |
| 5 | Titel/status toont voertuig en ETS2 | “Ik werk in het juiste doelproject.” | Ontwerpt verder | Projectmetadata en editorstatus zijn synchroon |

Succescriterium: geen map-, bestandsformaat- of exportkennis is nodig om met een
correcte ETS2-template te beginnen.

### Journey C — Afbeelding importeren

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | Canvas-hint en **Bestand → Afbeelding als laag…** | “Ik kan slepen of via het menu openen.” | Sleept bestand of kiest menuactie | Bestandsvalidatie start |
| 2 | Korte plaatsingsfeedback | “De afbeelding komt als aparte laag.” | Wacht zonder extra dialoog | Afbeelding wordt gecentreerd als nieuwe laag |
| 3 | Nieuwe thumbnail bovenaan en duidelijke selectie | “Dit is de laag die ik zojuist importeerde.” | Sleept met Move | Afbeelding, bounds en handles bewegen gezamenlijk |
| 4 | Status meldt bestandsnaam en afmetingen | “Import is geslaagd.” | Werkt verder | Import is onderdeel van normale undo-/saveworkflow |

Succescriterium: import vraagt hoogstens één bestandskeuze en de nieuwe laag is
onmiddellijk actief en transformeerbaar.

### Journey D — Nieuwe laag toevoegen

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | Duidelijke plus onder de laagstapel | “Plus betekent een nieuwe laag.” | Klikt **+** of drukt Insert | Transparante rasterlaag op canvasformaat wordt gemaakt |
| 2 | Nieuwe thumbnail met naam “Laag n” en selectieaccent | “Ik teken nu veilig op een eigen laag.” | Begint te tekenen | Alleen de nieuwe laag verandert |
| 3 | Contextmenu en dubbelklik op naam | “Ik kan deze laag organiseren.” | Hernoemt de laag | Nieuwe naam verschijnt direct in panel en properties |

Succescriterium: er verschijnt geen importdialoog; de plus heeft precies één
betekenis en de nieuwe laag is meteen actief.

### Journey E — AI gebruiken

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | Menu **AI** en optionele zijpaneelknop | “AI helpt mijn ontwerp, maar neemt het niet over.” | Opent AI-assistent | Zijpaneel opent naast het ongewijzigde canvas |
| 2 | Prompt, stijl en doel “Nieuwe laag” | “Ik hoef geen modelinstellingen te begrijpen.” | Beschrijft ontwerp en kiest stijl | Geldige aanvraag is klaar |
| 3 | Knop **Voorbeeld genereren** en voortgang | “Eerst bekijken, daarna pas plaatsen.” | Genereert | Preview verschijnt zonder het document te wijzigen |
| 4 | Knop **Als nieuwe laag plaatsen** | “Ik houd controle over mijn document.” | Accepteert preview | Resultaat komt via normale layerpipeline als geselecteerde laag |
| 5 | Ingeklapte sectie **Geavanceerd** | “Technische controle is beschikbaar als ik die nodig heb.” | Laat gesloten of opent bewust | Beginnersroute blijft rustig; experts behouden controle |

Succescriterium: sluiten of annuleren van AI verandert canvas, selectie en history
niet; acceptatie produceert één normale laaghandeling.

### Journey F — Exporteren

| Stap | Gebruiker ziet | Gebruiker denkt | Gebruiker doet | Resultaat |
|---|---|---|---|---|
| 1 | **Bestand → Exporteren** met “Afbeelding” en “Game-mod” | “Ik kies het resultaat, niet een technische exporter.” | Kiest gewenste bestemming | Alleen relevante opties verschijnen |
| 2 | Samenvatting: formaat, afmetingen, voertuig en waarschuwingen | “Ik weet wat TruckForge gaat maken.” | Corrigeert waarschuwing of bevestigt | Ongeldige export wordt vóór schrijven voorkomen |
| 3 | Primaire knop **Exporteren** | “Dit is de definitieve actie.” | Klikt | Voortgang verschijnt zonder editor te blokkeren |
| 4 | Resultaat met bestandspad en acties **Map openen** / **Testen** | “Mijn bestand is klaar en vindbaar.” | Opent map of sluit melding | Document blijft open en bewerkbaar |

Succescriterium: een normale afbeeldingsexport kost maximaal twee bewuste keuzes;
een game-export toont vooraf alle noodzakelijke validatie.

## 11. Standaard editorgedrag

Deze gedragscontracten zijn basisverwachtingen van de editor. Zij worden na
goedkeuring gefaseerd geïmplementeerd via de bestaande Sprint #1-architectuur en
vormen geen zelfstandig of parallel subsysteem.

### 11.1 Clipboardcontract

| Actie | Shortcut | Gedrag |
|---|---|---|
| Kopiëren | Ctrl+C | Kopieert de geselecteerde laag/lagen of, zodra beschikbaar, de actieve pixelselectie |
| Knippen | Ctrl+X | Kopieert en verwijdert de bron als één undoable transactie |
| Plakken | Ctrl+V | Maakt altijd een nieuwe laag en selecteert die direct |
| Op positie plakken | Ctrl+Shift+V | Reserve voor plakken op de oorspronkelijke documentpositie |

Regels:

- Plakken overschrijft nooit pixels of metadata van een bestaande laag.
- Multi-select wordt als één samengestelde clipboardhandeling behandeld; de
  onderlinge posities blijven behouden.
- Clipboarddata bevat een standaard Windows-afbeeldingsrepresentatie en, indien de
  bron TruckForge is, aanvullende laagmetadata in een eigen MIME-type.
- Externe afbeeldingen worden veilig geconverteerd naar een normale rasterlaag.
- Iedere cut/paste-handeling levert één atomair history-command en loopt voor
  selectie, laagtoevoeging, render en transformpositie via de bestaande managers.
- Het clipboard bewaart data, maar bezit geen selectie-, layer- of documentstate.

### 11.2 Canonieke shortcuts

#### Bestand en geschiedenis

| Actie | Shortcut |
|---|---|
| Nieuw document | Ctrl+N |
| Openen | Ctrl+O |
| Opslaan | Ctrl+S |
| Opslaan als | Ctrl+Shift+S |
| Exporteren | Ctrl+E |
| Undo | Ctrl+Z |
| Redo | Ctrl+Y en Ctrl+Shift+Z |

#### Lagen en selectie

| Actie | Shortcut |
|---|---|
| Nieuwe laag | Insert |
| Laag dupliceren | Ctrl+D |
| Laag verwijderen | Delete |
| Laag hernoemen | F2 |
| Alle lagen/selectie selecteren | Ctrl+A |
| Selectie opheffen | Ctrl+Shift+A |

`Ctrl+A` volgt de actieve context: bij een actieve pixelselectietool selecteert het
alle pixels; anders selecteert het alle bewerkbare lagen. De zichtbare menuomschrijving
maakt deze context expliciet.

#### Canvas

| Actie | Shortcut/input |
|---|---|
| Zoom in | Ctrl++ |
| Zoom uit | Ctrl+- |
| Passend in venster | Ctrl+0 |
| 100% | Ctrl+1 |
| Tijdelijke Hand Tool | Spatie vasthouden |
| Pannen | Middelste muisknop slepen |
| Zoomen | Muiswiel |

#### Tools

Voorgestelde UX 2.0-standaard:

| Tool | Shortcut |
|---|---|
| Move | V |
| Selection | S |
| Brush | B |
| Eraser | E |
| Fill | G |
| Color Picker | I |
| Text | T |
| Hand | H |
| Zoom | Z |

De huidige applicatie gebruikt voor enkele tools een andere Sprint #1-mapping.
Fase 2 bevat daarom een expliciete shortcutaudit en migratietest. Er mag per actie
maar één eigenaar van een shortcut bestaan; menu, toolbar en losse `QShortcut`
registreren nooit dezelfde combinatie parallel. De nieuwe mapping wordt pas actief
na afzonderlijke UX-goedkeuring en wordt dan overal tegelijk doorgevoerd.

## 12. Drag-and-drop

- Het hele documentgebied accepteert ondersteunde afbeeldingen vanuit Windows
  Verkenner en toont tijdens hover een duidelijke drop-indicator.
- Eén bestand wordt als één nieuwe, gecentreerde laag geïmporteerd.
- Meerdere bestanden worden in bronvolgorde als afzonderlijke lagen geïmporteerd
  en daarna gezamenlijk geselecteerd via `SelectionManager`.
- De volledige batch is één undoable importtransactie.
- Ongeldige bestanden blokkeren geldige bestanden niet; de statusbalk noemt compact
  hoeveel bestanden zijn geïmporteerd en welke zijn overgeslagen.
- Droppen op een bestaand item vervangt of overschrijft dat item nooit.

## 13. Contextmenu's

Het contextmenu toont alleen acties die voor de aangeklikte laag/selectie geldig en
geïmplementeerd zijn:

1. Nieuwe laag
2. Dupliceren
3. Hernoemen
4. Verwijderen
5. Samenvoegen, wanneer meerdere compatibele lagen zijn geselecteerd
6. Vergrendelen/ontgrendelen
7. Tonen/verbergen
8. Eigenschappen
9. Rasteriseren, pas zodra deze functie productierijp is

“Geen verborgen functies” betekent dat iedere geldige laagactie via dit menu of
het menu **Lagen** vindbaar is. Het betekent niet dat toekomstige of ongeldige
acties als dode bediening worden getoond. Destructieve acties staan onderaan en
gebruiken dezelfde commands/history als hun menu-equivalent.

## 14. Dubbelklikgedrag

| Doel | Gedrag |
|---|---|
| Laagnaam in LayerPanel | Inline hernoemen |
| Tekstlaag op canvas of in panel | Teksteditor openen |
| Afbeeldings-/rasterlaag | Relevante eigenschappen openen en focussen |

Dubbelklik voert geen destructieve transformatie uit en verandert niet onverwacht
van tool. Wanneer een laag vergrendeld is, mag inspectie wel maar bewerking niet.

### 11.3 Muis- en navigatiecontract

| Input | Gedrag |
|---|---|
| Muiswiel | Zoomen rond de cursorpositie |
| Shift+muiswiel | Horizontaal scrollen/pannen |
| Middelste muisknop slepen | Tijdelijk pannen, onafhankelijk van actieve tool |
| Dubbelklik middelste muisknop | Canvas passend in venster |
| Spatie vasthouden + slepen | Tijdelijke Hand Tool; loslaten herstelt vorige tool |

Zoom en pan wijzigen nooit documentpixels, selectie of history. Cursor, statusbalk
en zoompercentage geven onmiddellijk feedback. Trackpadondersteuning gebruikt
dezelfde zoom- en pancommando's en krijgt geen afwijkende state.

### 11.4 Permanent zichtbare statusbalk

De statusbalk heeft stabiele zones:

```text
┌────────────────┬─────────┬────────────────┬──────────────────┬─────────────┐
│ Actieve tool   │ Zoom    │ Canvaspositie  │ Geselecteerde laag│ Status      │
├────────────────┼─────────┼────────────────┼──────────────────┼─────────────┤
│ Move           │ 100%    │ X 124, Y 88    │ Laag 3 (2 totaal)│ Opgeslagen  │
└────────────────┴─────────┴────────────────┴──────────────────┴─────────────┘
```

Documentgrootte is permanent zichtbaar of bereikbaar vanuit de zoom/documentzone,
afhankelijk van beschikbare breedte. Bij smalle vensters verdwijnen eerst
secundaire details; actieve tool en statusmelding blijven altijd zichtbaar.
Informatieve resultaten gebruiken de statusbalk. Dialoogvensters zijn gereserveerd
voor noodzakelijke keuzes, fouten die actie vereisen en onomkeerbare gevolgen.

### 11.5 Dertigseconden-onboardingtest

Zonder uitleg of vooraf gelezen handleiding moet een nieuwe gebruiker binnen
dertig seconden aantoonbaar kunnen:

1. TruckForge openen in een bruikbaar leeg document;
2. een afbeelding naar het canvas slepen;
3. met de plusknop een nieuwe laag maken;
4. Brush vinden en een lijn tekenen;
5. Move vinden en de geïmporteerde laag verplaatsen;
6. de laatste handeling ongedaan maken;
7. Opslaan vinden.

De testleider geeft alleen de doelen, geen aanwijzingen. Tijd tot eerste juiste
actie en verkeerde klikken worden vastgelegd. Een mislukte taak leidt tot een
interfacewijziging of duidelijkere contextfeedback, niet tot een langere handleiding.

### 11.6 Gouden ontwerpregel

Voor iedere nieuwe UI-functie wordt vóór implementatie vastgelegd:

- Is zij binnen tien seconden vindbaar voor de bedoelde gebruiker?
- Past zij bij de huidige context?
- Ondersteunt zij het canvas of hoort zij in een tijdelijk zijpaneel/menu?
- Begrijpt een beginner de primaire route zonder deze functie te kennen?
- Volgt zij conventies die gebruikers van gangbare grafische editors herkennen?
- Hergebruikt zij de bestaande selectie-, layer-, transform-, render- en
  historycontracten zonder parallelle state?

Een “nee” blokkeert implementatie totdat het ontwerp is aangepast. Bekende editors
zijn referentie voor aangeleerde conventies, geen doel voor visuele kopie.

## 15. Niet-functionele UX-eisen

### Responsiviteit en feedback

- Iedere directe invoerhandeling geeft binnen circa 100 ms zichtbare feedback:
  cursorverandering, ingedrukte/actieve state, selectieaccent, statusmelding of
  voortgangsindicator.
- De 100 ms-grens betekent niet dat de volledige bewerking binnen 100 ms voltooid
  moet zijn; wel dat de applicatie de invoer aantoonbaar heeft ontvangen.
- Acties langer dan 500 ms tonen een niet-blokkerende busy-state.
- Acties waarvan de duur betekenisvol kan oplopen tonen voortgang, huidige fase en
  waar technisch veilig een annuleeractie.
- Statusfeedback gebruikt bij voorkeur de statusbalk; een modale dialoog wordt
  alleen gebruikt wanneer de gebruiker een noodzakelijke keuze moet maken.

### Niet-blokkerende lange processen

- AI-generatie, assetscans, imports van meerdere/grote bestanden en export mogen
  de Qt UI-thread nooit langdurig bezetten.
- Tijdens een achtergrondtaak blijven canvasnavigatie, vensterverplaatsing en
  veilige documentacties responsief.
- Acties die tijdelijk niet veilig zijn, worden zichtbaar en met reden uitgeschakeld;
  zij lijken niet klikbaar om vervolgens niets te doen.
- Voltooiing, annulering en foutstatus keren altijd terug naar een consistente
  editorstate zonder gedeeltelijk toegevoegde lagen of corrupte history.

### Schermformaten en High-DPI

- De volledige kernworkflow is bruikbaar vanaf 1280×720 tot en met 4K.
- Bij beperkte ruimte krimpt eerst secundaire informatie; canvas, toolrail, actieve
  laag en primaire acties blijven bereikbaar.
- Panelen krijgen minimum- en voorkeursmaten, maar blokkeren het canvas nooit door
  gezamenlijke harde breedtes.
- Iconen zijn schaalbaar of hebben correcte High-DPI-varianten en blijven scherp
  bij gangbare Windows-schaalfactoren van 100%, 125%, 150%, 175% en 200%.
- Tekst, hit targets en spacing volgen de effectieve DPI. Functionele bediening
  gebruikt geen absolute pixelcoördinaten als enige positioneringsbron.
- Tekst wordt niet afgekapt bij systeemfontschaling; waar nodig groeit of scrollt
  het paneel zonder controls over elkaar te leggen.

### Toetsenbord- en muistoegankelijkheid

- Iedere functie die met de muis bereikbaar is, heeft een toetsenbordroute via
  shortcut, menu, focusnavigatie of contextcommando.
- Tabvolgorde volgt de visuele en taaklogische volgorde.
- Focus is altijd zichtbaar en verdwijnt niet door een stijlregel.
- Contextmenuacties zijn ook in het hoofdmenu of via toetsenbord bereikbaar.
- Tooltips noemen de canonieke shortcut; menu en tooltip spreken elkaar nooit tegen.
- Drag-and-drop heeft een gelijkwaardige menu-/bestandsdialoogroute.
- Kleur is nooit de enige statusdrager: actieve tool, selectie, lock, waarschuwing
  en fout gebruiken tevens vorm, icoon, tekst of border.

### Meetbare kwaliteitscontrole

- Responsmetingen worden uitgevoerd op representatieve documenten en ondersteunde
  minimumhardware, niet alleen op een leeg canvas.
- Layouttests omvatten minimaal 1280×720, 1920×1080 en 3840×2160 met meerdere
  Windows-schaalfactoren.
- Elke lange taak krijgt tests voor starten, voortgang, annuleren, fout en succesvol
  afronden.
- De zes user journeys en dertigseconden-onboardingtest maken deel uit van iedere
  UX-releasecandidate.
- Een release faalt UX-validatie bij geblokkeerde UI, onbereikbare controls,
  ontbrekende focusfeedback of een kernhandeling zonder snelle visuele respons.

## 16. Wireframes met plaatsingsmotivatie

### Toolbar links

- Westerse interfaces worden linksboven gestart en verticaal gescand; de primaire
  gereedschappen zijn daardoor onmiddellijk vindbaar.
- Een smalle verticale rail gebruikt de overvloedige horizontale canvasruimte
  efficiënter dan een brede rij met project-, tool- en AI-acties door elkaar.
- Gereedschappen blijven tijdens scrollen, zoomen en panelwissels op één vaste plek.
- Kleurcontrols onder dezelfde rail liggen dichtbij Brush, Eraser, Fill en Pipet,
  maar concurreren niet met documentcommando's.

### Canvas in het midden

- Het ontwerp is het mentale en visuele hoofdobject en krijgt daarom de grootste,
  meest stabiele regio.
- Een centrale positie verkleint de gemiddelde muisafstand tussen tools links,
  properties rechts en directe manipulatie op het canvas.
- Minimaal circa 70% ruimte voorkomt dat zijpanelen het ontwerp domineren en geeft
  bij grote UV-templates een bruikbaar overzicht.

### Properties rechtsboven

- Properties zijn inspectie van de huidige tool/selectie en horen naast, niet in,
  het canvas.
- Rechtsboven is zichtbaar zonder de laagstapel te verdringen en sluit aan op het
  gebruikelijke patroon “object selecteren → rechts details aanpassen”.
- De bovenpositie voorkomt verspringen wanneer de laaglijst groeit.
- Contextuele inhoud beperkt oogbelasting: alleen waarden die nu betekenis hebben
  worden getoond.

### Layers rechtsonder

- De laagstapel is structurele documentinformatie en hoort visueel bij properties,
  maar heeft meer verticale groeiruimte nodig.
- Rechts plaatsen houdt thumbnails uit de tekenzone en ondersteunt de natuurlijke
  route canvasselectie → laagherkenning → eigenschapaanpassing.
- Rechtsonder blijft ruimte beschikbaar voor tientallen lagen zonder de toolrail
  of kleurenbediening langer te maken.

### AI als rechter zijpaneel

- AI is een optionele assistent en krijgt daarom geen permanent hoofdscherm.
- Een tijdelijk rechter zijpaneel houdt prompt en preview zichtbaar naast het
  document, zodat de gebruiker visueel kan vergelijken.
- Het paneel kan worden gesloten zonder werkruimte, tool of selectie te vervangen.

### Statusbalk onder

- Feedback onderaan informeert zonder dialoogvensters of canvasoverlays.
- Toolnaam links, document/zoom in het midden en resultaatmeldingen rechts vormen
  voorspelbare vaste ankers.
- Tijdelijke hints verdwijnen zonder de werkhandeling te onderbreken.

### Menu boven

- Bestand, export en configuratie zijn commando's, geen canvasgereedschappen.
- Hun conventionele bovenpositie verlaagt leertijd en maakt sneltoetsen ontdekbaar.
- Een volledige menustructuur biedt een betrouwbare tweede route zonder de toolbar
  met zelden gebruikte knoppen te vullen.

## 17. Migratieplan na goedkeuring

### Fase 0 — Baseline en contracttest

Scope: huidige schermen, shortcuts, signalen, tests en handmatige kernworkflow
vastleggen. Geen zichtbaar gedrag wijzigen.

Bruikbaarheidswaarborg: bestaande interface blijft volledig actief.  
Validatie: screenshots op referentieresoluties, volledige pytest-run en vastgelegde
handmatige route import → move → save.  
Terugvalpunt: huidige UX Sprint 001-interface.

### Fase 1 — Nieuwe layoutcontainers en directe startflow

Scope: verticale shellcontainers, centrale documentruimte, rechter inspector en
direct openen in een tijdelijk leeg document. Bestaande widgets worden eerst
ongewijzigd in de nieuwe containers geplaatst.

Bruikbaarheidswaarborg: projectwizard blijft vanuit Bestand bereikbaar; openen,
importeren, opslaan en exporteren behouden hun bestaande handlers.  
Validatie: start zonder wizard, lege laag actief, oud project openen, truckwizard
vanuit menu, vensterformaten 1280×720 tot 4K.  
Terugvalpunt: oude containerselectie achter één tijdelijke interne featureflag,
verwijderd zodra fase 1 is geaccepteerd.

### Fase 2 — Verticale toolbar en menuherindeling

Scope: bestaande werkende tools verplaatsen naar één toolrail; bestand-, AI- en
workspacecommando's naar hun menu/paneel verplaatsen. Geen nieuwe tool implementeren.

Bruikbaarheidswaarborg: toolnamen en shortcuts blijven gekoppeld aan dezelfde
ToolManager-acties; tijdelijk kunnen oude en nieuwe presentatie niet tegelijk
zichtbaar zijn.  
Validatie: volledige Tool Matrix, actieve state, cursor, shortcut en deactivatie
voor iedere zichtbare tool.  
Terugvalpunt: fase-1-shell met bestaande horizontale toolbar.

### Fase 3 — Professioneel LayerPanel

Scope: aparte visibility/lock-controls, inline rename, opacitypresentatie,
contextmenu en drag-and-drop. Reorder krijgt één expliciet LayerManager-commando;
de view wijzigt nooit rechtstreeks de modelvolgorde.

Bruikbaarheidswaarborg: plus, min, dupliceren, selectie en omhoog/omlaag blijven
beschikbaar totdat drag-and-drop volledig gevalideerd is.  
Validatie: single/multi-select, lock, visibility, rename, duplicate, reorder,
undo/redo, project reload en graphics-item-lifecycle.  
Terugvalpunt: fase-2-shell met huidig werkend LayerPanel.

### Fase 4 — Contextueel Properties-panel

Scope: contextmatrix voor Move, Rotate, Scale, Brush, Eraser, Fill en Layer.
Invoer stuurt transacties naar bestaande managers; gemengde multi-selectiewaarden
krijgen een expliciete mixed state.

Bruikbaarheidswaarborg: directe canvasmanipulatie blijft de primaire route en
werkt ook als het propertiespaneel verborgen is.  
Validatie: veld → model → graphics → handles → history, inclusief invalid input,
multi-select en undo/redo.  
Terugvalpunt: read-only propertiesweergave uit fase 3.

### Fase 5 — Canvas UX en Canvas Settings

Scope: neutrale achtergrond, checkerboard, UV visibility/opacity/color, zoom- en
panfeedback. Eén centraal Canvas Settings-model voedt de bestaande presentatie;
RenderEngine-contract en transformpipeline blijven ongewijzigd.

Bruikbaarheidswaarborg: instellingen krijgen veilige defaults en kunnen worden
gereset; documenten en exports slaan geen editorachtergrond in artwork op.  
Validatie: canvas rendering, verschillende zoomfactoren, UV-scherpte, transparantie,
performance op grote canvassen en exportpixelvergelijking.  
Terugvalpunt: klassieke achtergrondpreset via hetzelfde settingsmodel.

### Fase 6 — Vereenvoudigd AI-paneel

Scope: beginnerroute met prompt/stijl/doel, preview vóór plaatsing en ingeklapte
technische opties. Bestaande AI-service en layerplaatsing blijven behouden.

Bruikbaarheidswaarborg: alle huidige expertinstellingen blijven bereikbaar onder
Geavanceerd; AI-falen verandert het document niet.  
Validatie: open/sluit zonder statewijziging, generatie annuleren, foutafhandeling,
preview en acceptatie als één nieuwe laag.  
Terugvalpunt: bestaand AI-paneel binnen dezelfde dockcontainer.

### Fase 7 — Samenvoegen, toegankelijkheid en bevriezing

Scope: spacing/typografie, tabvolgorde, toegankelijke namen, high-DPI, tooltips,
shortcutconflicten, visuele en handmatige end-to-end QA.

Bruikbaarheidswaarborg: geen nieuwe functies; uitsluitend consistentie en bewezen
problemen herstellen.  
Validatie: alle user journeys, volledige pytest-suite, handmatige RC-matrix en
gebruikstest met een nieuwe gebruiker.  
Terugvalpunt: afzonderlijk goedgekeurde fase 1–6; geen big-bang rollback nodig.

### Migratieregel

Een fase begint pas wanneer de vorige fase groen en handmatig geaccepteerd is.
Tijdens migratie bestaat nooit meer dan één actieve route voor selectie, transform,
synchronisatie, rendering of history. Tijdelijke presentatieflags mogen alleen een
volledige oude of nieuwe container kiezen en worden na acceptatie verwijderd.

## 18. Implementatiefasen in één overzicht

1. Startflow: direct leeg document, wizard alleen via Bestand.
2. Shell: menuherindeling, verticale toolrail, 70/30 werkruimte.
3. LayerPanel: state-iconen, rename, opacity en veilige reordercommando's.
4. Properties: contextmatrix en transacties via bestaande managers.
5. Canvaspresentatie: centraal Canvas Settings-model, checkerboard en UV-controls.
6. AI-paneel: vereenvoudigde standaardweergave en ingeklapte advanced options.
7. Toegankelijkheid, sneltoetsaudit, visuele QA en volledige regressievalidatie.

Elke fase krijgt eigen regressietests en kan worden teruggedraaid zonder een
parallel architectuurpad achter te laten.

## 19. Acceptatiecriteria

- App start zonder wizard direct in een bruikbaar leeg document.
- Eerste gebruiker kan binnen 30 seconden importeren, tekenen, laag toevoegen,
  verplaatsen en export vinden.
- Canvas gebruikt bij gangbare venstergrootten minimaal circa 70% van het centrale
  werkgebied.
- Actieve tool, actieve laag en selectie zijn zonder interpretatie zichtbaar.
- Geen zichtbare hoofdknop verwijst naar ontbrekend of onbetrouwbaar gedrag.
- Properties tonen alleen geldige contextinstellingen.
- AI blijft optioneel en neemt het editorcentrum nooit over.
- Alle Sprint #1-regressies blijven groen.
- Implementatie start pas na expliciete goedkeuring van dit masterplan.

## 20. Vijfjaars-schaalmodel

De interface wordt ontworpen voor honderd of meer functies zonder honderd zichtbare
bedieningen. Groei wordt verdeeld over stabiele lagen:

```text
Altijd zichtbaar
└─ 8–10 primaire tools, canvas, actieve laag, basisstatus

Contextueel zichtbaar
└─ toolopties, selectie-eigenschappen, laagstatus, relevante snelle acties

Op verzoek zichtbaar
└─ docks zoals AI, assets, geschiedenis, kleur en validatie

Via commando/menu vindbaar
└─ document-, afbeelding-, laag-, export- en beheeracties

Geavanceerd
└─ providerinstellingen, technische exportdetails, diagnostics en specialistische opties
```

### Schaalregels

- De primaire toolrail groeit niet voorbij één schermhoogte. Nieuwe tools worden
  gegroepeerd, contextueel aangeboden of vervangen een oudere primaire route.
- Panelen zijn docks met een duidelijke taak, niet permanente verzamelplaatsen.
- Een paneel toont standaard maximaal één primaire taak en één primaire actie.
- Nieuwe functies gebruiken de bestaande navigatiecategorieën. Een nieuw hoofdmenu
  vereist een nieuwe, duurzame gebruikersactiviteit—niet alleen een nieuw component.
- Geavanceerde instellingen onthouden hun open/dicht-status per gebruiker, maar
  openen bij een nieuwe gebruiker standaard ingeklapt.
- Zoekbare commando's kunnen later als command palette worden toegevoegd zonder
  de zichtbare basisinterface uit te breiden.
- Werkruimtepresets kunnen later panelen herschikken voor schilderen, templates of
  export, terwijl het canvas en de kernnavigatie op dezelfde plaats blijven.
- Functies mogen technisch uitbreiden zonder selectie-, transform-, render- of
  historylogica in de UI te dupliceren.

### Vindbaarheidstoets

Voor iedere release worden minimaal de zes user journeys uit dit document getest
met iemand die de nieuwe functie niet heeft gebouwd. Per gevraagde kernactie wordt
gemeten:

- tijd tot de eerste juiste klik;
- aantal verkeerde klikken;
- behoefte aan mondelinge uitleg;
- herkenning van de actieve tool en laag;
- herstel na een fout via Undo.

Een kernactie die niet binnen tien seconden wordt gevonden, faalt de UX-review.
Een taak die uitleg nodig heeft, faalt de beginnersroute. Geavanceerde functies
mogen meer ontdekking vragen, maar moeten vanuit hun logische context bereikbaar
zijn en mogen de beginnersroute niet ingewikkelder maken.

## 21. Status van deze specificatie

Dit masterplan is leidend voor toekomstige UI-ontwikkeling zodra het expliciet als
officiële UX 2.0-specificatie is goedgekeurd. Tot dat moment blijft de
implementatiestop actief. `SelectionManager`, `TransformManager`,
`apply_transform_state`, `HistoryManager`, `LayerManager` en `RenderEngine` blijven
de enige technische bronnen van waarheid waarop alle toekomstige UI aansluit.

### StudioShell-contract

`StudioShell` is uitsluitend een vervangbare presentatielaag. Zij organiseert
layout, docking, panelhosts, menubalk, toolbars, statusbalk, canvaspositionering,
documenttabs en workspacepresentatie. Zij bevat geen beslissingen over lagen,
selectie, transforms, undo/redo, rendering, AI of projecten.

De modulaire shellstructuur is voorbereid op groei zonder toekomstige functies nu
al te implementeren:

```text
StudioShell
├─ MenuBar (extern door MainWindow/QMainWindow gehost)
├─ LeftToolDock / ToolBar
├─ ContextBar
├─ DocumentTabs
├─ CanvasHost
├─ InspectorDock
│  ├─ Properties
│  └─ Layers
├─ StatusBar (extern door MainWindow/QMainWindow gehost)
└─ toekomstige WorkspaceManager-interface
```

Modules communiceren uitsluitend met UI-signalen. De applicatiecoördinator koppelt
die intenties aan bestaande backendmanagers. Daardoor kan StudioShell later worden
vervangen voor multi-document, dockprofielen, meerdere monitoren, plugins en
uitbreidbare toolbars zonder backendcode te wijzigen.
