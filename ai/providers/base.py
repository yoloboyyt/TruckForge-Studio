from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum

from PySide6.QtGui import QImage


class AICapability(StrEnum):
    IMAGE_GENERATION = "image_generation"
    INPAINT = "inpaint"
    OUTPAINT = "outpaint"
    UPSCALE = "upscale"
    BACKGROUND_REMOVAL = "background_removal"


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
    provider: str = "local"
    width: int = 1024
    height: int = 1024


@dataclass(slots=True)
class GenerationResult:
    image: QImage
    provider: str
    model: str
    generation_time: float


class AIProvider(ABC):
    name = "base"
    capabilities = frozenset({AICapability.IMAGE_GENERATION})

    def is_available(self) -> bool:
        return True

    @abstractmethod
    def generate(self, request: GenerationRequest) -> GenerationResult:
        raise NotImplementedError
