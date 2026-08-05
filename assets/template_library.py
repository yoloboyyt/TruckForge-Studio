from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class TemplateMatch:
    vehicle_id: str
    path: str
    confidence: str
    reason: str


@dataclass(frozen=True, slots=True)
class TemplateScanReport:
    examined: int
    linked: tuple[TemplateMatch, ...]
    pending: tuple[TemplateMatch, ...]
    warnings: tuple[str, ...]
    from_cache: bool = False


class TemplateLibraryService:
    TEMPLATE_EXTENSIONS = {".png", ".dds"}
    PREVIEW_EXTENSIONS = {".png", ".jpg", ".jpeg"}
    EXTENSIONS = TEMPLATE_EXTENSIONS | PREVIEW_EXTENSIONS

    def __init__(self, settings, repository, output_root):
        self.settings=settings; self.repository=repository; self.output_root=Path(output_root)

    def libraries(self): return tuple(Path(path) for path in self.settings.get("template_libraries", []) if path)

    def add_library(self, directory):
        directory=Path(directory).resolve()
        if not directory.is_dir(): raise ValueError(f"Templatebibliotheek bestaat niet: {directory}")
        values=[str(path) for path in self.libraries()]
        if str(directory) not in values: values.append(str(directory)); self.settings.set("template_libraries",values)
        return self.scan_library(directory)

    def scan_all(self, force=False):
        return tuple(self.scan_library(path,force) for path in self.libraries())

    def scan_library(self, directory, force=False):
        directory=Path(directory).resolve(); fingerprint=self._fingerprint(directory); output=self.output_root/fingerprint; report_path=output/"template-scan.json"
        if report_path.is_file() and not force:
            data=json.loads(report_path.read_text(encoding="utf-8")); report=self._report(data,True)
            self.repository.add_extension_directory(output); return report
        linked=[]; pending=[]; warnings=[]; examined=0
        for path in sorted(directory.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in self.EXTENSIONS: continue
            examined += 1
            if path.suffix.lower() not in self.TEMPLATE_EXTENSIONS:
                continue
            matches=self._matches(path)
            if len(matches)==1 and matches[0].confidence=="exact": linked.append(matches[0])
            else: pending.extend(matches)
        output.mkdir(parents=True,exist_ok=True); self._write_catalog(output,linked)
        payload={"examined":examined,"linked":[asdict(item) for item in linked],"pending":[asdict(item) for item in pending],"warnings":warnings,"from_cache":False}
        report_path.write_text(json.dumps(payload,indent=2,ensure_ascii=False),encoding="utf-8"); self.repository.add_extension_directory(output)
        return self._report(payload,False)

    def link_template(self, vehicle_id, template_path):
        vehicle=self.repository.require(vehicle_id); template_path=Path(template_path).resolve()
        if not template_path.is_file() or template_path.suffix.lower() not in self.TEMPLATE_EXTENSIONS:
            raise ValueError("Selecteer een geldige PNG- of DDS-template.")
        output=self.output_root/"manual-links"; output.mkdir(parents=True,exist_ok=True); self._write_catalog(output,[TemplateMatch(vehicle_id,str(template_path),"confirmed","Handmatig bevestigd")]); self.repository.add_extension_directory(output); return self.repository.require(vehicle_id)

    def _matches(self,path):
        metadata={}
        sidecar=path.with_suffix(".json")
        if sidecar.is_file():
            try: metadata=json.loads(sidecar.read_text(encoding="utf-8"))
            except (OSError,json.JSONDecodeError): pass
        normalized=self._normalize(str(path)); explicit=str(metadata.get("vehicle_id","")).casefold()
        exact=[]; probable=[]
        for vehicle in self.repository.templates():
            aliases={vehicle.id,*vehicle.metadata.get("aliases",[]),vehicle.game_path.split("/")[-1]}
            if explicit and explicit==vehicle.id.casefold(): exact.append(TemplateMatch(vehicle.id,str(path),"exact","Metadata vehicle_id")); continue
            if any(self._normalize(alias) and self._normalize(alias) in normalized for alias in aliases): exact.append(TemplateMatch(vehicle.id,str(path),"exact","Interne vehicle-id of alias")); continue
            tokens=(self._normalize(vehicle.manufacturer),self._normalize(vehicle.model))
            if all(token and token in normalized for token in tokens): probable.append(TemplateMatch(vehicle.id,str(path),"confirmation_required","Merk en model lijken overeen te komen"))
        return exact if exact else probable

    def _write_catalog(self,output,matches):
        by_kind={"truck":[],"trailer":[]}
        for match in matches:
            vehicle=self.repository.require(match.vehicle_id); priority=80 if match.confidence=="confirmed" else 50; record={"id":vehicle.id,"kind":vehicle.kind,"game":vehicle.game,"name":vehicle.name,"game_path":vehicle.game_path,"uv_template":match.path,"preview":vehicle.preview,"metadata":{"source_format":"template_library","template_source":"Manual Link" if priority==80 else "External Library","template_priority":priority,"match_confidence":match.confidence,"match_reason":match.reason}}
            by_kind[vehicle.kind].append(record)
        for kind,records in by_kind.items():
            path=output/f"{kind}_database.json"
            existing=[]
            if path.is_file():
                try: existing=json.loads(path.read_text(encoding="utf-8")).get("records",[])
                except (OSError,json.JSONDecodeError): pass
            merged={record["id"]:record for record in existing}
            merged.update({record["id"]:record for record in records})
            path.write_text(json.dumps({"schema_version":1,"records":list(merged.values())},indent=2,ensure_ascii=False),encoding="utf-8")

    def _fingerprint(self,directory):
        digest=hashlib.sha256()
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path.suffix.lower() in self.EXTENSIONS|{".json"}:
                stat=path.stat(); digest.update(str(path.relative_to(directory)).encode()); digest.update(f"{stat.st_size}:{stat.st_mtime_ns}".encode())
        return digest.hexdigest()

    @staticmethod
    def _normalize(value): return re.sub(r"[^a-z0-9]+","",str(value).casefold())
    @staticmethod
    def _report(data,cached): return TemplateScanReport(data["examined"],tuple(TemplateMatch(**item) for item in data["linked"]),tuple(TemplateMatch(**item) for item in data["pending"]),tuple(data["warnings"]),cached)
