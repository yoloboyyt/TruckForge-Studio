from PySide6.QtGui import QImage

from ai.manager import AIManager
from ai.providers.base import AICapability, GenerationRequest


class OutpaintTask:
    def __init__(self, manager: AIManager): self.manager = manager
    def execute(self, image: QImage, request: GenerationRequest):
        provider = self.manager.providers[request.provider]
        if AICapability.OUTPAINT not in provider.capabilities: raise NotImplementedError(f"{provider.name} ondersteunt geen outpaint.")
        raise NotImplementedError("Provider-specifieke outpaint-adapter is nog niet aangesloten.")
