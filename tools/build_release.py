from __future__ import annotations

import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    version = json.loads((root / "app" / "version.json").read_text(encoding="utf-8"))
    output = root / "build"
    output.mkdir(exist_ok=True)
    metadata = {
        **version,
        "entry_point": "main.py",
        "artifact_name": f"TruckForge-Studio-{version['version']}-{version['release_channel']}-{version['build']}",
    }
    path = output / "build-metadata.json"
    path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
