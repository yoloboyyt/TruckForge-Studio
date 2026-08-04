import unittest
from pathlib import Path

from app.context import AppContext
from editor.layers.ai_layer import AILayer
from ai.providers.local_provider import LocalPreviewProvider
from ai.providers.base import GenerationRequest


class VehicleSelectionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.context = AppContext(project_root=self.root)

    def test_selection_configures_project_and_export_profile(self):
        selection = self.context.vehicle_selection.select("scania.s_2016")
        project = self.context.project.current
        self.assertEqual(project.vehicle_id, "scania.s_2016")
        self.assertEqual(project.vehicle_kind, "truck")
        self.assertIn("vehicle/truck/scania.s", selection.export_profile.game_path)
        self.assertEqual(project.metadata["vehicle"]["manufacturer"], "Scania")

    def test_export_engine_uses_selected_vehicle_profile(self):
        self.context.vehicle_selection.select("scs.box")
        result = LocalPreviewProvider().generate(GenerationRequest("test", seed=1))
        self.context.project.current.layers.add(AILayer(result.image, {}))
        plan = self.context.export.plan(self.context.project.current)
        self.assertEqual(plan.compression, "DXT5")
        self.assertIn("vehicle/trailer_owned/scs.box", plan.paintjob_root)


if __name__ == "__main__":
    unittest.main()
