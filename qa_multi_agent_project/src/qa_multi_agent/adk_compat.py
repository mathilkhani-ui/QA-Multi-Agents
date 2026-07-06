"""Small ADK-style metadata classes for the local fallback runtime."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Tool:
    """ADK-style tool descriptor used by the local MVP."""

    name: str
    description: str
    function: Callable[..., Any] | None = None


@dataclass(frozen=True)
class Agent:
    """ADK-style agent descriptor.

    This keeps the project easy to migrate to Google ADK while the current
    workflow still runs through the local Python orchestrator.
    """

    model: str
    name: str
    description: str
    instruction: str
    tools: list[Tool] = field(default_factory=list)
