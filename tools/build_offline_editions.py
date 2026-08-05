from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def run(*args): subprocess.run([str(arg) for arg in args], check=True)
def sha256(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda:stream.read(4*1024*1024),b""):digest.update(block)
    return digest.hexdigest()


def zip_tree(output, app_root, resources=None):
    with zipfile.ZipFile(output,"w",zipfile.ZIP_STORED,allowZip64=True) as archive:
        for path in sorted(app_root.rglob("*")):
            if path.is_file(): archive.write(path,path.relative_to(app_root).as_posix())
        if resources:
            for path in sorted(Path(resources).rglob("*")):
                if path.is_file(): archive.write(path,(Path("resources")/path.relative_to(resources)).as_posix())


def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--staging",required=True); parser.add_argument("--installers-only",action="store_true"); args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]; staging=Path(args.staging).resolve(); resources=staging/"resources"
    if not all((resources/f"templates/{game}/index.json").is_file() for game in ("ets2","ats")): raise ValueError("Staging bevat niet beide indexen")
    version=json.loads((root/"app/version.json").read_text(encoding="utf-8")); label=f"{version['version']}-{version['release_channel']}-{version['build']}-Windows"
    release=root/"dist"/f"{version['version']}-{version['release_channel']}-{version['build']}"; release.mkdir(parents=True,exist_ok=True)
    app_dist=root/"build/offline-app"; work=root/"build/offline-pyinstaller"; separator=";"
    data_args = ["--add-data", f"{root/'app/version.json'}{separator}app"]
    for path in sorted((root / "branding").iterdir()):
        if path.is_file() and path.suffix.lower() in {".json", ".qss", ".png", ".ico"}:
            data_args.extend(("--add-data", f"{path}{separator}branding"))
    for path in sorted((root / "ets2/database").glob("*.json")):
        data_args.extend(("--add-data", f"{path}{separator}ets2/database"))
    if not args.installers_only:
        run(sys.executable,"-m","PyInstaller","--noconfirm","--clean","--windowed","--onedir","--name","TruckForgeStudio","--distpath",app_dist,"--workpath",work,"--specpath",root/"build",*data_args,root/"main.py")
    app_root=app_dist/"TruckForgeStudio"
    artifacts=[]
    for edition, bundled in (("Standard",None),("Full",resources)):
        portable=release/f"TruckForge-Studio-{label}-{edition}-Portable.zip"; setup=release/f"TruckForge-Studio-{label}-{edition}-Setup.exe"
        if not args.installers_only: zip_tree(portable,app_root,bundled)
        installer_args=[sys.executable,"-m","PyInstaller","--noconfirm","--clean","--onefile","--console","--name",setup.stem,"--distpath",release,"--workpath",root/f"build/offline-installer-{edition.lower()}","--specpath",root/"build","--add-data",f"{root/'app/version.json'}{separator}.","--add-data",f"{app_root}{separator}payload"]
        if bundled: installer_args.extend(("--add-data",f"{bundled}{separator}payload/resources"))
        installer_args.append(root/"tools/installer_entry.py"); run(*installer_args); artifacts.extend((portable,setup))
    if not args.installers_only: run(sys.executable,"-m","pip","wheel",root,"--no-deps","--no-build-isolation","--wheel-dir",release)
    artifacts.extend(release.glob("*.whl")); checksums={path.name:{"sha256":sha256(path),"size":path.stat().st_size} for path in artifacts}
    (release/"SHA256SUMS.txt").write_text("\n".join(f"{data['sha256']}  {name}" for name,data in checksums.items())+"\n",encoding="ascii")
    manifest=json.loads((resources/"templates/manifest.json").read_text(encoding="utf-8"))
    metadata={**version,"platform":"Windows","editions":["Standard","Full"],"carsmaniac_attribution":"ETS2 and ATS template packs created by Carsmaniac. Used with permission. Carsmaniac retains ownership of the original template assets.","template_manifest_sha256":manifest["manifest_sha256"],"template_index_version":manifest["index_version"],"template_games":manifest["games"],"artifacts":checksums}
    (release/"release-metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8"); print(release)


if __name__=="__main__":main()
