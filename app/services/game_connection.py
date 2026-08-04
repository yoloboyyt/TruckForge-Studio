from __future__ import annotations

from pathlib import Path

from assets.scanner.models import ImportSource


class GameConnectionService:
    def __init__(self, settings, discovery, importer, database_directory):
        self.settings=settings; self.discovery=discovery; self.importer=importer; self.database_directory=Path(database_directory)

    def linked(self, game):
        value=self.settings.get(f"{game.lower()}_installation")
        return self.discovery.validate(game, Path(value)) if value else None

    def connect(self, game, path):
        result=self.discovery.validate(game, Path(path))
        if not result.valid:
            raise ValueError(f"Deze map lijkt niet de {game}-installatiemap te zijn: {result.path}. Ontbreekt: {', '.join(result.missing)}. Selecteer de hoofdmap met het uitvoerbare gamebestand en base.scs.")
        self.settings.set(f"{game.lower()}_installation", str(result.path))
        return result

    def scan(self, game, use_cache=True):
        connection=self.linked(game)
        if not connection or not connection.valid: raise ValueError(f"{game} is niet geldig gekoppeld.")
        source=ImportSource.ETS2 if game=="ETS2" else ImportSource.ATS
        return self.importer.import_assets(connection.path, source, self.database_directory, use_cache)
