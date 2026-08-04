from ai.manager import AIManager
from ai.providers.base import GenerationRequest, GenerationResult


class GenerateSkinTask:
    def __init__(self, manager: AIManager): self.manager = manager
    def execute(self, request: GenerationRequest) -> GenerationResult: return self.manager.generate(request)
