from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone

from ai.providers.base import AIProvider, GenerationRequest, GenerationResult
from ai.providers.local_provider import LocalPreviewProvider


@dataclass(frozen=True, slots=True)
class GenerationRecord:
    request: GenerationRequest
    result: GenerationResult
    created: str


class AIManager:
    """Provider registry and generation orchestration, independent of UI."""

    def __init__(self, providers: Iterable[AIProvider] | None = None):
        self.providers: dict[str, AIProvider] = {}
        self.history: list[GenerationRecord] = []
        for provider in providers or (LocalPreviewProvider(),):
            self.register_provider(provider)

    def register_provider(self, provider: AIProvider) -> None:
        if provider.name in self.providers:
            raise ValueError(f"AI-provider is al geregistreerd: {provider.name}")
        self.providers[provider.name] = provider

    def generate(self, request: GenerationRequest) -> GenerationResult:
        provider = self.providers.get(request.provider)
        if provider is None:
            raise KeyError(f"Onbekende AI-provider: {request.provider}")
        if not provider.is_available():
            raise RuntimeError(f"AI-provider is niet beschikbaar: {request.provider}")
        result = provider.generate(request)
        self.history.append(GenerationRecord(request, result, datetime.now(timezone.utc).isoformat()))
        return result

    def available_providers(self) -> tuple[str, ...]:
        return tuple(name for name, provider in self.providers.items() if provider.is_available())
