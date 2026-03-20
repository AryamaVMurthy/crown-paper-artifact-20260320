"""Typed stage metadata used by manifests, simulator, and scheduler."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StageDefinition:
    """Concrete stage lane that can appear in a workload manifest."""

    stage_id: str
    family: str
    backend: str
    description: str
    hybrid_allowed: bool = False
    verified: bool = True
    notes: str = ""
