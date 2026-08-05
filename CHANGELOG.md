# Changelog

All notable changes to TruckForge Studio are documented here.

## [1.1.0 RC1] - 2026-08-05 — Build 20260804.5

- Added Standard and Full Offline distribution profiles for Windows.
- Added deterministic, read-only ETS2/ATS Carsmaniac resource indexes with NFC Unicode support.
- Added packaged PNG templates and retained PSD source assets without storing licensed packs in Git.
- Added safe junk filtering, validation, SHA-256 provenance and isolated local staging.
- Added built-in template discovery, safe confidence matching and template-only ATS catalog records.
- Added Carsmaniac attribution throughout About, Credits, Asset Manager, installer and distribution metadata.
- Added reproducible macOS/Linux packaging configuration; those platforms remain unbuilt and untested in this Windows environment.

## [1.1.0 RC1] - 2026-08-05 — Build 20260804.4

- Added separate Paint Job Packer metadata and Carsmaniac UV-template providers.
- Added safe local directory and ZIP imports without automatic downloads or scraping.
- Added PNG/PSD detection, PSD flattening, duplicate detection and guarded confidence matching.
- Added source provenance with location, version/commit, date, SHA-256, scan time and license information.
- Added provider controls to missing-template actions, first-run setup and Asset Manager.
- Added incremental external-source change checks while preserving existing catalog records.

## [1.1.0 RC1] - 2026-08-05 — Build 20260804.3

- Added validated ETS2/ATS discovery across multiple Steam libraries and safe manual game linking.
- Added separate game, documents, mod, packer, template-library, project, cache, build and backup locations.
- Added deterministic PNG/DDS template matching and explicit missing-template actions.
- Rebuilt the Asset Browser around a central game selector and scoped asset categories.
- Replaced duplicate vehicle navigation with a status/action dashboard.
- Added per-file incremental background scanning with live counters, cancellation and reindex actions.
- Added schema-backed settings migration with a pre-migration backup.

## [1.1.0 RC1] - 2026-08-04 — Build 20260804.2

### Added

- Professional five-step manual game-test wizard for ETS2 and ATS.
- Signed local validation records with build, game, vehicle, variant, asset and SHA-256 data.
- Validation matrix with game-ready, failed and stale-after-change states.
- First-run setup for game, mod, packer, project, temporary and backup locations.
- Automatic pre-export backups and database snapshots.
- User-focused error dialog with diagnostics copy and log-folder actions.
- Reproducible Windows portable, installer, wheel and checksum build pipeline.

### Changed

- Release presentation is now `TruckForge Studio 1.1.0 RC1`.
- Build number increased to `20260804.2` while the product version remains 1.1.0.
- Test Mod now requires all manual confirmations and exact environment metadata.

### Validation

- Game-ready records are invalidated when the template hash changes.
- Full product compatibility remains unclaimed until a genuine ETS2 truck and trailer pass in-game testing.

### Known limitations

- RC1 has not been certified against a genuine ETS2 truck and trailer in this environment.
- The official SCS Game Archive Packer remains a separately installed external dependency.

## [1.1.0] - 2026-08-04 — Build 20260804.1

### Added

- Direct truck and trailer click-to-design workflow with centered canvas and layers.
- Modular AI provider foundation and headless-safe local preview generation.
- Asset Import Wizard for ETS2, ATS, Paint Job Packer and extracted asset folders.
- Cached asset scanner and generated truck, trailer, template, paintjob and material databases.
- Asset Manager with installation status for games, templates, previews, paintjobs and AI assets.
- Project serialization with self-contained raster layer storage.
- DXT5 DDS, TOBJ, MAT, SII, manifest, thumbnail and SCS generation.
- Auto Export to configurable ETS2 and ATS mod directories.
- Official SCS Game Archive Packer adapter with automatic detection and HashFS v2 extraction path.
- Test Mod workflow with game.log.txt analysis and per-variant validation results.

### Changed

- Product branding changed from ETS2 AI Skin Studio to TruckForge Studio.
- Default project directory changed to `Documents/TruckForge Studio/Projects/`.
- Vehicle selection now activates with one click when the correct template is installed.
- Version and build metadata now come from one central source.

### Fixed

- Local AI preview no longer crashes in headless test environments.
- Imported asset paths remain valid outside the application repository.
- Re-selecting the active vehicle no longer destroys design layers.

### Performance

- Asset lists load lazily and preview images use a bounded LRU cache.
- Scanner results and extracted archive locations are fingerprinted and cached.

### Validation

- Export validates DDS signatures and DDS–TOBJ–MAT references before packaging.
- Game-ready status requires structural validation and a newer clean game log.
- Regression coverage includes ETS2 truck/trailer workflows and ATS-ready data paths.

### Migration

- Legacy projects under `Documents/ETS2 AI Skin Studio/Projects/` are discovered read-only.
- User data is never moved or copied automatically.

### Known limitations

- Built-in vehicles only show a correct UV template when the genuine asset is installed or imported.
- The official SCS Game Archive Packer must be installed separately unless its licence explicitly permits redistribution.
- Final in-game compatibility still depends on the selected game version and genuine vehicle assets.
