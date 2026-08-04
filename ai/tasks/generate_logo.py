from dataclasses import replace

from ai.manager import AIManager
from ai.providers.base import GenerationRequest, GenerationResult


class GenerateLogoTask:
    def __init__(self, manager: AIManager): self.manager = manager
    def execute(self, request: GenerationRequest) -> GenerationResult:
        return self.manager.generate(replace(request, style=f"Vector logo, {request.style}"))
