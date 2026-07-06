"""End-to-end QA multi-agent workflow."""

from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path

from qa_multi_agent.agents.qa_lead_agent import QALeadAgent
from qa_multi_agent.config import Settings, load_settings
from qa_multi_agent.llm import create_llm_client
from qa_multi_agent.models import AgentContext
from qa_multi_agent.observability.logger import setup_logger
from qa_multi_agent.observability.metrics import build_metrics, save_metrics
from qa_multi_agent.observability.tracer import TraceRecorder
from qa_multi_agent.session.memory_service import MemoryService
from qa_multi_agent.session.session_service import SessionService
from qa_multi_agent.tools.requirement_tools import parse_requirement_text
from qa_multi_agent.tools.rendering_tools import (
    render_json_output,
    render_markdown_report,
)
from qa_multi_agent.tools.validation_tools import validate_qa_output


class QAWorkflow:
    """Run the local QA multi-agent workflow and persist outputs."""

    TOOL_NAMES = [
        "parse_requirement_text",
        "detect_platforms",
        "generate_test_case_id",
        "classify_test_type",
        "classify_automation_candidate",
        "validate_qa_output",
        "render_markdown_report",
        "render_json_output",
        "request_human_approval",
        "create_jira_issue_draft",
        "create_xray_test_plan_draft",
        "create_xray_test_execution_draft",
        "trigger_gitlab_pipeline_draft",
    ]

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()
        self.logger = setup_logger(self.settings.resolved_logs_dir)
        self.session_service = SessionService()
        self.memory_service = MemoryService(self.settings.resolved_memory_path)
        self.llm_client = create_llm_client(self.settings)

    def run(
        self,
        requirement_text: str,
        user_id: str = "local_user",
        requirement_name: str | None = None,
    ) -> dict:
        """Run the workflow from requirement text and return run metadata."""
        self.logger = setup_logger(self.settings.resolved_logs_dir)
        started = time.perf_counter()
        run_id = self._build_run_id(
            requirement_text=requirement_text,
            runs_dir=self.settings.resolved_runs_dir,
            requirement_name=requirement_name,
        )
        run_dir = self.settings.resolved_runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        session = self.session_service.create_session(user_id=user_id)
        trace = TraceRecorder(run_id=run_id, session_id=session.session_id)
        trace.set_input_summary(
            {
                "requirement_length": len(requirement_text),
                "requirement_name": requirement_name or "",
                "llm_provider": self.settings.llm_provider,
                "model_name": self.settings.model_name,
            }
        )
        self.session_service.add_event(
            session.session_id,
            "workflow_started",
            {"run_id": run_id, "input_length": len(requirement_text)},
        )
        self.logger.info("Workflow started: %s", run_id)

        context = AgentContext(
            run_id=run_id,
            session_id=session.session_id,
            requirement_text=requirement_text,
            state={"memory": self.memory_service.load()},
        )
        qa_lead = QALeadAgent(self.llm_client, self.logger)
        output, agent_results = qa_lead.coordinate(context)
        output["run_id"] = run_id
        output["session_id"] = session.session_id

        validation = validate_qa_output(output)
        output["validation"] = validation
        for result in agent_results:
            trace.add_agent_step(
                result.agent_name,
                {
                    "output_keys": list(result.output.keys()),
                    "error_count": len(result.errors),
                },
            )
            for error in result.errors:
                trace.add_error(error)
        for tool_name in self.TOOL_NAMES:
            trace.add_tool_call(tool_name, {"status": "used_or_available_in_workflow"})

        all_cases = output.get("test_cases", [])
        review_scores = output.get("qa_review", {}).get("scores", {})
        metrics = build_metrics(
            agents_run=len(agent_results) + 1,
            tools_called=len(self.TOOL_NAMES),
            total_duration=time.perf_counter() - started,
            generated_test_cases=len(all_cases),
            automation_candidates=len(output.get("automation_matrix", [])),
            review_scores=review_scores,
        )
        output["metrics_summary"] = metrics

        final_json = render_json_output(output)
        final_markdown = render_markdown_report(output)
        (run_dir / "final_output.json").write_text(
            json.dumps(final_json, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
        (run_dir / "final_report.md").write_text(final_markdown, encoding="utf-8")
        save_metrics(metrics, run_dir / "metrics.json")
        trace.set_output_summary(
            {
                "test_case_count": len(all_cases),
                "automation_matrix_count": len(output.get("automation_matrix", [])),
                "validation": validation,
            }
        )
        trace.save(run_dir / "trace.json")
        self.session_service.add_event(
            session.session_id,
            "workflow_completed",
            {"run_id": run_id, "run_dir": str(run_dir)},
        )
        self.logger.info("Workflow completed: %s", run_id)
        self._close_logger()
        return {
            "run_id": run_id,
            "session_id": session.session_id,
            "run_dir": run_dir,
            "output": output,
            "metrics": metrics,
        }

    @staticmethod
    def _build_run_id(
        requirement_text: str, runs_dir: Path, requirement_name: str | None = None
    ) -> str:
        """Build a readable, filesystem-safe run identifier from the requirement."""
        source_title = (requirement_name or "").strip()
        if not source_title:
            profile = parse_requirement_text(requirement_text)
            source_title = (
                profile.get("feature_summary")
                or profile.get("primary_object")
                or "qa run"
            )
        base = re.sub(r"[^a-zA-Z0-9]+", "-", source_title.lower()).strip("-")
        base = re.sub(r"-+", "-", base)[:80].strip("-") or "qa-run"
        if requirement_name:
            return base
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        candidate = f"{base}-{timestamp}"
        if not (runs_dir / candidate).exists():
            return candidate
        suffix = 2
        while (runs_dir / f"{candidate}-{suffix}").exists():
            suffix += 1
        return f"{candidate}-{suffix}"

    def _close_logger(self) -> None:
        """Close file handlers so Windows temp cleanup can release directories."""
        for handler in list(self.logger.handlers):
            handler.close()
            self.logger.removeHandler(handler)


def run_workflow_from_file(input_path: Path, settings: Settings | None = None) -> dict:
    """Run the QA workflow from a text file."""
    requirement_text = input_path.read_text(encoding="utf-8")
    return QAWorkflow(settings=settings).run(requirement_text)
