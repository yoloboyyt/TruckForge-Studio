from ai.providers.base import AIProvider, GenerationRequest, GenerationResult


class StableDiffusionProvider(AIProvider):
    name = "stable_diffusion"

    def __init__(self, endpoint: str | None = None): self.endpoint = endpoint
    def is_available(self) -> bool: return bool(self.endpoint)
    def generate(self, request: GenerationRequest) -> GenerationResult: raise NotImplementedError("Stable Diffusion-adapter vereist een endpoint.")
