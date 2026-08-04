from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from PySide6.QtGui import QImage


@dataclass(slots=True)
class GenerationRequest:
    prompt: str
    negative_prompt: str = ""
    style: str = "Realistisch"
    seed: int = 0
    steps: int = 30
    cfg: float = 7.0
    model: str = "local-preview"
    target: str = "truck"
    template_id: str = ""


@dataclass(slots=True)
class GenerationResult:
    image: QImage
    provider: str
    model: str
    generation_time: float


class AIProvider(ABC):
    name = "base"

    @abstractmethod
    def generate(self, request: GenerationRequest) -> GenerationResult:
        raise NotImplementedError
