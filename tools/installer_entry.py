from __future__ import annotations

import os
import shutil
import sys
import zipfile
import json
from pathlib import Path


def main():
    bundle_root = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    version = json.loads((bundle_root / "version.json").read_text(encoding="utf-8"))
    if "--version" in sys.argv:
        print(f"{version['product_name']} {version['version']} {version['release_channel']} Installer — Build {version['build']}")
        return 0
    print("ETS2 and ATS template packs created by Carsmaniac. Used with permission. Carsmaniac retains ownership of the original template assets.")
    bundle = next(iter(bundle_root.glob("TruckForge-Studio-*-portable.zip")), None)
    payload_directory = bundle_root / "payload"
    if bundle is None and not payload_directory.is_dir():
        print("Installatiepakket bevat geen payload.", file=sys.stderr); return 1
    target = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "TruckForge Studio"
    backup = target.with_name("TruckForge Studio.backup")
    try:
        if backup.exists(): shutil.rmtree(backup)
        if target.exists(): target.replace(backup)
        target.mkdir(parents=True)
        if payload_directory.is_dir():
            shutil.copytree(payload_directory, target, dirs_exist_ok=True)
        else:
            with zipfile.ZipFile(bundle) as archive: archive.extractall(target)
        if backup.exists(): shutil.rmtree(backup)
        print(f"TruckForge Studio geïnstalleerd in {target}")
        print("De officiële SCS Game Archive Packer moet apart worden geïnstalleerd voor HashFS v2.")
        return 0
    except Exception as error:
        if target.exists(): shutil.rmtree(target)
        if backup.exists(): backup.replace(target)
        print(f"Installatie mislukt: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
