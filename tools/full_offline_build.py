from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from assets.builtin.indexer import ATTRIBUTION, BuiltinTemplateIndexer
from assets.providers.common import sha256_path


def load_sources(root):
    config = root / "local.full-build.json"
    data = json.loads(config.read_text(encoding="utf-8")) if config.is_file() else {}
    ets2 = os.environ.get("TRUCKFORGE_ETS2_TEMPLATE_SOURCE") or data.get("ets2_source")
    ats = os.environ.get("TRUCKFORGE_ATS_TEMPLATE_SOURCE") or data.get("ats_source")
    if not ets2 or not ats: raise ValueError("Stel beide templatebronnen in via environment of local.full-build.json.")
    return Path(ets2), Path(ats)


def stage(root, destination=None):
    ets2, ats = load_sources(root)
    owned = destination is None
    destination = Path(destination or tempfile.mkdtemp(prefix="truckforge-full-staging-"))
    resources = destination / "resources/templates"
    indexer = BuiltinTemplateIndexer()
    report = {"staging": str(destination), "sources": {"ETS2": str(ets2), "ATS": str(ats)}, "games": {}}
    try:
        for game, source in (("ETS2", ets2), ("ATS", ats)):
            payload = indexer.scan_and_stage(game, source, resources)
            report["games"][game] = summarize(payload)
        manifest = {"edition": "full", "index_version": indexer.INDEX_VERSION,
                    "attribution": ATTRIBUTION, "games": report["games"]}
        manifest["manifest_sha256"] = sha256_json(manifest)
        (resources / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        report["status"] = "staged"; return destination, report
    except Exception as error:
        report["status"] = "failed"; report["error"] = str(error)
        (root / "build").mkdir(exist_ok=True)
        (root / "build/full-offline-failure.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        if owned: shutil.rmtree(destination, ignore_errors=True)
        raise


def summarize(payload):
    records = payload["records"]
    return {"files": len(records), "png": sum(item["file_type"] == "png" for item in records),
            "psd": sum(item["file_type"] == "psd" for item in records),
            "trucks": len({item["model"] for item in records if item["vehicle_type"] == "truck"}),
            "trailers": len({item["model"] for item in records if item["vehicle_type"] == "trailer"}),
            "accessories": sum(item["classification"] == "accessory_template" for item in records),
            "documentation": sum(item["classification"] in ("documentation", "missing_parts_information") for item in records),
            "ignored": payload["ignored"], "bytes": sum(item["file_size"] for item in records),
            "png_bytes": sum(item["file_size"] for item in records if item["file_type"] == "png"),
            "psd_bytes": sum(item["file_size"] for item in records if item["file_type"] == "psd")}


def sha256_json(data):
    import hashlib
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--stage-only", action="store_true"); parser.add_argument("--output")
    args=parser.parse_args(); root=Path(__file__).resolve().parents[1]
    destination, report=stage(root, args.output)
    report_path=root/"build/full-offline-stage-report.json"; report_path.parent.mkdir(exist_ok=True); report_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(destination)


if __name__ == "__main__": main()
