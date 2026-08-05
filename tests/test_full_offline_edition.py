import json
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from assets.builtin.indexer import ATTRIBUTION, BuiltinTemplateIndexer
from assets.builtin.integration import BuiltinTemplateIntegration
from assets.builtin.runtime import BuiltinTemplateResources
from ets2.database.repository import TemplateRepository


class FullOfflineEditionTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory(); self.root=Path(self.temporary.name)
        self.ets2=self.root/"source-ets2"; self.ats=self.root/"source-ats"; self.ets2.mkdir(); self.ats.mkdir()
        self.staging=self.root/"staging/resources/templates"; self.indexer=BuiltinTemplateIndexer()

    def tearDown(self): self.temporary.cleanup()
    def png(self, root, relative):
        path=root/relative; path.parent.mkdir(parents=True,exist_ok=True); Image.new("RGBA",(4,4),"white").save(path); return path
    def psd(self, root, relative):
        path=root/relative; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(b"8BPS"+b"\0"*24); return path

    def test_valid_ets2_and_ats_sources_are_separate_and_recursive(self):
        self.png(self.ets2,"Scania R & S/Cabin/Template.png"); self.png(self.ats,"Peterbilt 389/Template.png")
        ets=self.indexer.scan_and_stage("ETS2",self.ets2,self.staging); ats=self.indexer.scan_and_stage("ATS",self.ats,self.staging)
        self.assertEqual(ets["records"][0]["game"],"ETS2"); self.assertEqual(ats["records"][0]["game"],"ATS")
        self.assertNotEqual(ets["records"][0]["resource_path"],ats["records"][0]["resource_path"])

    def test_missing_source_is_rejected(self):
        with self.assertRaises(FileNotFoundError): self.indexer.scan_and_stage("ETS2",self.root/"missing",self.staging)

    def test_junk_zero_byte_and_macos_files_are_ignored_by_reason(self):
        self.png(self.ets2,"Truck/Template.png"); (self.ets2/"._Template.psd").write_bytes(b"fork")
        (self.ets2/"Thumbs.db").write_bytes(b"x"); (self.ets2/"desktop.ini").write_bytes(b"x")
        (self.ets2/"empty.png").touch(); mac=self.ets2/"__MACOSX"; mac.mkdir(); (mac/"x.png").write_bytes(b"x")
        result=self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)
        self.assertEqual(result["ignored"]["macos_resourcefork"],1); self.assertEqual(result["ignored"]["__MACOSX"],1)
        self.assertEqual(result["ignored"]["os_metadata"],2); self.assertEqual(result["ignored"]["nul_bytes"],1)

    def test_unicode_is_nfc_without_damaging_display_names(self):
        for name in ("Kässbohrer K.SCS","Kögel Cargo","Schwarzmüller Reefer"): self.png(self.ets2,f"{name}/Template.png")
        records=self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)["records"]
        names={item["model"] for item in records}
        self.assertIn("Kässbohrer K.SCS",names); self.assertIn("Kögel Cargo",names); self.assertIn("Schwarzmüller Reefer",names)
        self.assertTrue(all(unicodedata.is_normalized("NFC",item["normalized_name"]) for item in records))

    def test_png_psd_documentation_accessory_truck_and_trailer_classification(self):
        self.png(self.ets2,"Scania R & S/Template.png"); self.psd(self.ets2,"Scania R & S/Template.psd")
        self.png(self.ets2,"Scania R & S/Accessories/Mirrors.png"); self.png(self.ets2,"Krone Profi Liner & Paper Liner/Body.png")
        (self.ets2/"Scania R & S/Missing parts.txt").write_text("info",encoding="utf-8")
        classes={item["classification"] for item in self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)["records"]}
        self.assertTrue({"full_truck_template","psd_source","accessory_template","trailer_body","missing_parts_information"}<=classes)

    def test_corrupt_png_and_psd_are_ignored(self):
        (self.ets2/"bad.png").write_bytes(b"bad"); (self.ets2/"bad.psd").write_bytes(b"bad")
        ignored=self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)["ignored"]
        self.assertEqual(ignored["corrupte_png"],1); self.assertEqual(ignored["corrupte_psd"],1)

    def test_duplicate_hashes_and_identifiers_are_deterministic(self):
        first=self.png(self.ets2,"Truck/A.png"); (self.ets2/"Truck/B.png").write_bytes(first.read_bytes())
        one=self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)["records"]
        two=self.indexer.scan_and_stage("ETS2",self.ets2,self.root/"second")["records"]
        self.assertEqual([x["internal_identifier"] for x in one],[x["internal_identifier"] for x in two])
        self.assertEqual(sum(bool(x["duplicate_of"]) for x in one),1)

    def test_standard_has_no_builtin_claim_and_full_runs_without_source(self):
        self.png(self.ets2,"Truck/Template.png"); self.png(self.ats,"Truck/Template.png")
        self.indexer.scan_and_stage("ETS2",self.ets2,self.staging); self.indexer.scan_and_stage("ATS",self.ats,self.staging)
        resources_root=self.root/"staging/resources"; (resources_root/"templates/manifest.json").write_text('{"edition":"full"}',encoding="utf-8")
        full=BuiltinTemplateResources(resources_root); standard=BuiltinTemplateResources(resources_root,"standard")
        self.assertTrue(full.available); self.assertFalse(standard.available)
        self.assertTrue(full.open_template(full.load_index("ETS2")["records"][0]).is_file())
        self.assertNotIn(str(self.ets2),json.dumps(full.load_index("ETS2")))

    def test_builtin_assets_are_read_only_and_credit_is_present(self):
        resources=BuiltinTemplateResources(self.root/"resources","full")
        with self.assertRaises(PermissionError): resources.assert_read_only_target(self.root/"resources/templates/x.png")
        self.assertIn("Carsmaniac",ATTRIBUTION); self.assertIn("Used with permission",ATTRIBUTION)

    def test_short_one_letter_model_is_not_probably_matched(self):
        database=self.root/"database"; database.mkdir()
        record={"id":"renault.t","kind":"truck","game":"ETS2","name":"Renault T","manufacturer":"Renault","model":"T","game_path":"vehicle/truck/renault.t","uv_template":"","preview":""}
        (database/"truck_database.json").write_text(json.dumps([record]),encoding="utf-8")
        resources=BuiltinTemplateResources(self.root/"resources","full")
        integration=BuiltinTemplateIntegration(resources,TemplateRepository(database),self.root/"output")
        self.assertEqual(integration._matches("ETS2","T"),[])
        self.assertEqual(integration._matches("ETS2","Renault T")[0][0],100)

    def test_missing_game_catalog_gets_safe_template_only_record(self):
        self.png(self.ats,"Peterbilt 389/Template.png")
        self.indexer.scan_and_stage("ATS",self.ats,self.staging)
        self.indexer.scan_and_stage("ETS2",self.ets2,self.staging)
        resources_root=self.root/"staging/resources"; (resources_root/"templates/manifest.json").write_text('{"edition":"full"}',encoding="utf-8")
        database=self.root/"empty-database"; database.mkdir()
        repository=TemplateRepository(database); output=self.root/"catalog"
        BuiltinTemplateIntegration(BuiltinTemplateResources(resources_root),repository,output).materialize()
        linked=TemplateRepository(database,(output,)).trucks[0]
        self.assertEqual(linked.game,"ATS"); self.assertTrue(linked.metadata["template_only"])
        self.assertTrue(Path(linked.uv_template).is_file())


if __name__=="__main__": unittest.main()
