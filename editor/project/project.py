"""
========================================================
    ETS2 AI Skin Studio V3

            Project

        Version : 3.0.0

    By Yoloboy YT and OpenAI
========================================================
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from editor.managers.layermanager import LayerManager


@dataclass(slots=True)
class Project:

    # =====================================================
    # Identity
    # =====================================================

    uuid: str = field(default_factory=lambda: str(uuid4()))

    name: str = "Untitled"

    version: str = "3.0.0"

    author: str = ""

    company: str = ""

    # =====================================================
    # ETS2
    # =====================================================

    truck: str | None = None

    vehicle_id: str | None = None

    vehicle_kind: str | None = None

    template: str | None = None

    game: str = "ETS2"

    # =====================================================
    # Managers
    # =====================================================

    layers: LayerManager = field(default_factory=LayerManager)

    # =====================================================
    # State
    # =====================================================

    modified: bool = False

    created: datetime = field(default_factory=datetime.now)

    last_saved: datetime | None = None

    # =====================================================
    # Metadata
    # =====================================================

    metadata: dict = field(default_factory=dict)
