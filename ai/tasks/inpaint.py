from PySide6.QtGui import QImage

from ai.manager import AIManager
from ai.providers.base import AICapability, GenerationRequest


class InpaintTask:
    def __init__(self, manager: AIManager): self.manager = manager
    def execute(self, image: QImage, mask: QImage, request: GenerationRequest):
        provider = self.manager.providers[request.provider]
        if AICapability.INPAINT not in provider.capabilities: raise NotImplementedError(f"{provider.name} ondersteunt geen inpaint.")
        raise NotImplementedError("Provider-specifieke inpaint-adapter is nog niet aangesloten.")
