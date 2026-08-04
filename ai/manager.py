from __future__ import annotations

from ai.providers.base import AIProvider, GenerationRequest, GenerationResult
from ai.providers.local_provider import LocalPreviewProvider


class AIManager:
    def __init__(self):
        self.providers: dict[str, AIProvider] = {}
        self.register_provider(LocalPreviewProvider())

    def register_provider(self, provider: AIProvider) -> None:
        self.providers[provider.name] = provider

    def generate(self, request: GenerationRequest, provider: str = "local") -> GenerationResult:
        if provider not in self.providers:
            raise KeyError(f"Onbekende AI-provider: {provider}")
        return self.providers[provider].generate(request)
