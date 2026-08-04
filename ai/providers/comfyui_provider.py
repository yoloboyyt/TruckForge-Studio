from ai.providers.base import AIProvider, GenerationRequest, GenerationResult


class ComfyUIProvider(AIProvider):
    name = "comfyui"

    def __init__(self, endpoint: str | None = None): self.endpoint = endpoint
    def is_available(self) -> bool: return bool(self.endpoint)
    def generate(self, request: GenerationRequest) -> GenerationResult: raise NotImplementedError("ComfyUI-adapter vereist een endpoint en workflow.")
