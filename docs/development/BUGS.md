# TruckForge Studio — Bugs

TruckForge Studio  
Versie: 1.1.0  
Build: 20260804.5  
Git Commit: c82a18a  
Datum: 2026-08-06 00:25:45  
Session ID: d34afe75-f763-43f9-8e3c-bcf91450cd8c

## Open

Geen open bugs.

## Opgelost

### BUG-001 — Verwijderd QGraphicsPixmapItem gebruikt door handles

Oplossing: Scene-items worden vóór verwijdering van hun layer ontkoppeld; handles valideren wrapper en scene ownership.  
Commit: nog niet gecommit  
Teststatus: 33 tests en 8 subtests geslaagd
