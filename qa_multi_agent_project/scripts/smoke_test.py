"""Smoke test for the local QA multi-agent workflow."""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from qa_multi_agent.config import load_settings  # noqa: E402
from qa_multi_agent.workflow.qa_workflow import QAWorkflow  # noqa: E402


def main() -> int:
    os.environ["LLM_PROVIDER"] = "mock"
    requirement_text = (
        "As a user, I want to enter counterparty information so that I can "
        "register the counterparty after required-field and external-system "
        "validation succeeds."
    )
    result = QAWorkflow(settings=load_settings(PROJECT_ROOT)).run(requirement_text)
    run_dir = Path(result["run_dir"])
    expected = [
        run_dir / "final_report.md",
        run_dir / "final_output.json",
        run_dir / "trace.json",
        run_dir / "metrics.json",
    ]
    missing = [path for path in expected if not path.exists()]
    if missing:
        print("SMOKE TEST FAILED")
        for path in missing:
            print(f"Missing: {path}")
        return 1
    print("SMOKE TEST PASSED")
    print(f"Run directory: {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
