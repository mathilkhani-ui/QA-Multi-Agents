"""Metrics collection and persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_metrics(
    *,
    agents_run: int,
    tools_called: int,
    total_duration: float,
    generated_test_cases: int,
    automation_candidates: int,
    review_scores: dict[str, int],
) -> dict[str, Any]:
    """Build a metrics payload for a run."""
    return {
        "number_of_agents_run": agents_run,
        "number_of_tools_called": tools_called,
        "total_duration_seconds": round(total_duration, 3),
        "number_of_generated_test_cases": generated_test_cases,
        "number_of_automation_candidates": automation_candidates,
        "review_scores": review_scores,
    }


def save_metrics(metrics: dict[str, Any], path: Path) -> None:
    """Write metrics to disk."""
    path.write_text(
        json.dumps(metrics, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )
