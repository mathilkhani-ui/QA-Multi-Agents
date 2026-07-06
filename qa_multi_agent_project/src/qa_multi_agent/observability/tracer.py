"""Trace collection and persistence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from qa_multi_agent.models import utc_now_iso


class TraceRecorder:
    """Collect agent and tool trace events for a run."""

    def __init__(self, run_id: str, session_id: str) -> None:
        self.trace: dict[str, Any] = {
            "run_id": run_id,
            "session_id": session_id,
            "agent_steps": [],
            "tools_called": [],
            "inputs_summary": {},
            "outputs_summary": {},
            "errors": [],
            "timestamps": {"started_at": utc_now_iso(), "ended_at": None},
        }

    def set_input_summary(self, summary: dict[str, Any]) -> None:
        self.trace["inputs_summary"] = summary

    def add_agent_step(self, agent_name: str, summary: dict[str, Any]) -> None:
        self.trace["agent_steps"].append(
            {"timestamp": utc_now_iso(), "agent_name": agent_name, "summary": summary}
        )

    def add_tool_call(self, tool_name: str, summary: dict[str, Any]) -> None:
        self.trace["tools_called"].append(
            {"timestamp": utc_now_iso(), "tool_name": tool_name, "summary": summary}
        )

    def add_error(self, error: str) -> None:
        self.trace["errors"].append({"timestamp": utc_now_iso(), "error": error})

    def set_output_summary(self, summary: dict[str, Any]) -> None:
        self.trace["outputs_summary"] = summary

    def save(self, path: Path) -> None:
        self.trace["timestamps"]["ended_at"] = utc_now_iso()
        path.write_text(
            json.dumps(self.trace, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
        )
