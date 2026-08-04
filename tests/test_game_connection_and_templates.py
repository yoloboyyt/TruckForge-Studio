import json
import tempfile
import unittest
from pathlib import Path

from app.settings import ApplicationSettings
from assets.scanner.models import ImportSource
from assets.scanner.scanner import AssetScanner, ScanCancelled
from assets.template_library import TemplateLibraryService
from ets2.database.repository import TemplateRepository
from integrations.steam.discovery import SteamGameDiscovery


class FixedSteamDiscovery(SteamGameDiscovery):
    def __init__(self, root):
        super().__init__(home=root, platform="nt")
        self.root = root

    def _steam_roots(self):
        return (self.root,)


class GameConnectionAndTemplateTests(unittest.TestCase):
    def test_discovers_multiple_steam_libraries_and_validates_games(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "Steam"
            second = Path(temporary) / "SecondLibrary"
            (root / "steamapps").mkdir(parents=True)
            (root / "steamapps" / "libraryfolders.vdf").write_text(
                f'"libraryfolders" {{ "0" {{ "path" "{root}" }} '
                f'"1" {{ "path" "{second}" }} }}', encoding="utf-8"
            )
            ets2 = root / "steamapps/common/Euro Truck Simulator 2"
            ats = second / "steamapps/common/American Truck Simulator"
            for game, executable in ((ets2, "eurotrucks2.exe"), (ats, "amtrucks.exe")):
                (game / "bin/win_x64").mkdir(parents=True)
                (game / "bin/win_x64" / executable).touch()
                (game / "base.scs").touch()

            found = FixedSteamDiscovery(root).discover()

            self.assertEqual({item.game for item in found}, {"ETS2", "ATS"})
            self.assertTrue(all(item.valid for item in found))

    def test_settings_migration_creates_backup_and_preserves_old_values(self):
        with tempfile.TemporaryDirectory() as temporary:
            documents = Path(temporary)
            directory = documents / "TruckForge Studio"
            directory.mkdir()
            original = {"ets2_path": "D:/ETS2", "template_paths": ["D:/UV"]}
            (directory / "settings.json").write_text(json.dumps(original), encoding="utf-8")

            settings = ApplicationSettings(documents)

            self.assertEqual(settings.get("ets2_installation"), "D:/ETS2")
            self.assertEqual(settings.get("template_libraries"), ["D:/UV"])
            self.assertTrue((directory / "settings.schema1.backup.json").is_file())

    def test_template_library_links_exact_id_but_not_jpeg_preview(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            database = root / "database"
            library = root / "library"
            database.mkdir(); library.mkdir()
            record = {"id": "scania.s", "kind": "truck", "game": "ETS2",
                      "name": "Scania S", "manufacturer": "Scania", "model": "S",
                      "game_path": "vehicle/truck/scania.s", "uv_template": "", "preview": ""}
            (database / "truck_database.json").write_text(json.dumps([record]), encoding="utf-8")
            (library / "scania.s.png").touch()
            (library / "scania.s-preview.jpg").touch()
            settings = _MemorySettings()
            repository = TemplateRepository(database)
            service = TemplateLibraryService(settings, repository, root / "generated")

            report = service.add_library(library)

            self.assertEqual(report.examined, 2)
            self.assertEqual(len(report.linked), 1)
            self.assertTrue(repository.require("scania.s").uv_template.endswith("scania.s.png"))

    def test_scanner_can_be_cancelled_without_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "template.png").touch()
            with self.assertRaises(ScanCancelled):
                AssetScanner().scan(root, ImportSource.ASSET_FOLDER, "fingerprint", cancelled=lambda: True)


class _MemorySettings:
    def __init__(self): self.data = {}
    def get(self, key, default=None): return self.data.get(key, default)
    def set(self, key, value): self.data[key] = value


if __name__ == "__main__":
    unittest.main()
