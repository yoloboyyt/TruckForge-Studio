from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)


def sha256(path):
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1024*1024),b""): digest.update(block)
    return digest.hexdigest()


def main():
    root=Path(__file__).resolve().parents[1]; version=json.loads((root/"app/version.json").read_text(encoding="utf-8")); label=f"{version['version']}-{version['release_channel']}-{version['build']}"; release=root/"dist"/label; release.mkdir(parents=True,exist_ok=True)
    separator=";" if sys.platform=="win32" else ":"
    app_dist=root/"build"/"windows-dist"; work=root/"build"/"pyinstaller"
    if not (app_dist/"TruckForgeStudio/TruckForgeStudio.exe").is_file():
        run(sys.executable,"-m","PyInstaller","--noconfirm","--clean","--windowed","--onedir","--name","TruckForgeStudio","--distpath",app_dist,"--workpath",work,"--specpath",root/"build","--add-data",f"{root/'app/version.json'}{separator}app","--add-data",f"{root/'branding'}{separator}branding","--add-data",f"{root/'ets2/database'}{separator}ets2/database",root/"main.py")
    portable=release/f"TruckForge-Studio-{label}-portable.zip"
    with zipfile.ZipFile(portable,"w",zipfile.ZIP_DEFLATED) as archive:
        for path in (app_dist/"TruckForgeStudio").rglob("*"):
            if path.is_file(): archive.write(path,path.relative_to(app_dist/"TruckForgeStudio"))
    installer=release/f"TruckForge-Studio-{label}-Setup.exe"
    run(sys.executable,"-m","PyInstaller","--noconfirm","--clean","--onefile","--console","--name",installer.stem,"--distpath",release,"--workpath",root/"build/installer-work","--specpath",root/"build","--add-data",f"{portable}{separator}.","--add-data",f"{root/'app/version.json'}{separator}.",root/"tools/installer_entry.py")
    run(sys.executable,"-m","pip","wheel",root,"--no-deps","--no-build-isolation","--wheel-dir",release)
    artifacts=sorted(path for path in release.iterdir() if path.suffix.lower() in (".zip",".exe",".whl"))
    checksum=release/"SHA256SUMS.txt"; checksum.write_text("\n".join(f"{sha256(path)}  {path.name}" for path in artifacts)+"\n",encoding="ascii")
    metadata={**version,"artifacts":[{"name":path.name,"sha256":sha256(path),"size":path.stat().st_size} for path in artifacts]}; (release/"release-metadata.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    print(release)


if __name__=="__main__": main()
