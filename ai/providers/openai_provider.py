from ai.providers.base import AIProvider, GenerationRequest, GenerationResult


class OpenAIProvider(AIProvider):
    """OpenAI provider boundary; activation requires explicit API-key configuration."""

    name = "openai"

    def generate(self, request: GenerationRequest) -> GenerationResult:
        raise RuntimeError("OpenAI-provider is nog niet geconfigureerd met een API-sleutel.")
