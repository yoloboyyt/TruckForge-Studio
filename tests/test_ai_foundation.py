import unittest

from PySide6.QtGui import QColor, QImage

from ai.manager import AIManager
from ai.providers.base import GenerationRequest
from ai.providers.local_provider import LocalPreviewProvider
from ai.tasks.remove_background import RemoveBackgroundTask
from ai.tasks.upscale import UpscaleTask


class AIFoundationTests(unittest.TestCase):
    def test_generation_is_provider_driven_and_recorded(self):
        manager = AIManager([LocalPreviewProvider()])
        result = manager.generate(GenerationRequest("gold truck", seed=42, width=512, height=768))
        self.assertEqual((result.image.width(), result.image.height()), (512, 768))
        self.assertEqual(len(manager.history), 1)
        self.assertEqual(manager.history[0].request.seed, 42)

    def test_duplicate_provider_is_rejected(self):
        manager = AIManager([LocalPreviewProvider()])
        with self.assertRaises(ValueError): manager.register_provider(LocalPreviewProvider())

    def test_upscale_validates_supported_factors(self):
        image = QImage(10, 20, QImage.Format.Format_ARGB32)
        self.assertEqual(UpscaleTask().execute(image, 4).size(), QImage(40, 80, QImage.Format.Format_ARGB32).size())
        with self.assertRaises(ValueError): UpscaleTask().execute(image, 3)

    def test_background_removal_creates_alpha(self):
        image = QImage(4, 4, QImage.Format.Format_ARGB32); image.fill(QColor("white")); image.setPixelColor(2, 2, QColor("black"))
        result = RemoveBackgroundTask().execute(image)
        self.assertEqual(result.pixelColor(0, 0).alpha(), 0)
        self.assertEqual(result.pixelColor(2, 2).alpha(), 255)


if __name__ == "__main__": unittest.main()
