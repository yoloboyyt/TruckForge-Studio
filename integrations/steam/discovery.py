from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GameInstallation:
    game: str
    path: Path
    valid: bool
    missing: tuple[str, ...] = ()


class SteamGameDiscovery:
    GAMES = {
        "ETS2": ("Euro Truck Simulator 2", "eurotrucks2.exe", "227300"),
        "ATS": ("American Truck Simulator", "amtrucks.exe", "270880"),
    }
    PATH_PATTERN = re.compile(r'"path"\s+"([^"]+)"', re.IGNORECASE)

    def __init__(self, home: Path | None = None, platform: str | None = None):
        self.home = Path(home or Path.home())
        self.platform = platform or os.name

    def discover(self, saved_paths=()) -> tuple[GameInstallation, ...]:
        roots = list(self._steam_roots())
        libraries = set()
        for root in roots:
            root = root.expanduser()
            libraries.add(root)
            libraries.update(self._libraries(root))
        results = {}
        for saved in (Path(path) for path in saved_paths if path):
            for game, (folder, _, _) in self.GAMES.items():
                if saved.name.casefold() == folder.casefold() or self.validate(game, saved).valid:
                    validated = self.validate(game, saved)
                    results[(game, str(saved).casefold())] = validated
        for library in libraries:
            common = library / "steamapps" / "common"
            for game, (folder, _, _) in self.GAMES.items():
                candidate = common / folder
                if candidate.exists():
                    validated = self.validate(game, candidate)
                    results[(game, str(candidate).casefold())] = validated
        return tuple(sorted(results.values(), key=lambda item: (item.game, str(item.path))))

    def validate(self, game: str, path: Path) -> GameInstallation:
        path = Path(path).expanduser().resolve()
        definition = self.GAMES[game]
        executable = path / "bin" / "win_x64" / definition[1]
        if self.platform != "nt":
            executable_ok = (path / "bin").is_dir()
        else:
            executable_ok = executable.is_file()
        missing = []
        if not executable_ok:
            missing.append(str(executable.relative_to(path)) if self.platform == "nt" else "bin/")
        if not (path / "base.scs").is_file() and not (path / "def").is_dir():
            missing.append("base.scs of uitgepakte def/")
        return GameInstallation(game, path, not missing, tuple(missing))

    def steam_uri(self, game="ETS2") -> str:
        return f"steam://nav/games/details/{self.GAMES[game][2]}"

    def _steam_roots(self):
        candidates = []
        if self.platform == "nt":
            candidates.extend((Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Steam", Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Steam"))
            try:
                import winreg
                for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
                    for key_name in (r"Software\Valve\Steam", r"Software\WOW6432Node\Valve\Steam"):
                        try:
                            with winreg.OpenKey(hive, key_name) as key:
                                candidates.append(Path(winreg.QueryValueEx(key, "SteamPath")[0]))
                        except OSError:
                            pass
            except ImportError:
                pass
        elif sys_platform() == "darwin":
            candidates.append(self.home / "Library/Application Support/Steam")
        else:
            candidates.extend((self.home / ".steam/steam", self.home / ".local/share/Steam"))
        return tuple(dict.fromkeys(candidates))

    def _libraries(self, steam_root):
        path = steam_root / "steamapps" / "libraryfolders.vdf"
        if not path.is_file():
            return ()
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return ()
        return tuple(Path(value.replace("\\\\", "\\")) for value in self.PATH_PATTERN.findall(text))


def sys_platform():
    import sys
    return sys.platform
