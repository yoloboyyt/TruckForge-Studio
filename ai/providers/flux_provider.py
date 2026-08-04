from ai.providers.base import AIProvider, GenerationRequest, GenerationResult


class FluxProvider(AIProvider):
    name = "flux"

    def __init__(self, endpoint: str | None = None): self.endpoint = endpoint
    def is_available(self) -> bool: return bool(self.endpoint)
    def generate(self, request: GenerationRequest) -> GenerationResult: raise NotImplementedError("Flux-adapter vereist providerconfiguratie.")
