"""CLI for running the local QA multi-agent workflow."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from qa_multi_agent.config import load_settings  # noqa: E402
from qa_multi_agent.workflow.qa_workflow import QAWorkflow  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the QA multi-agent workflow.")
    source = parser.add_mutually_exclusive_group(required=False)
    source.add_argument("--input", type=Path, help="Path to a requirement text file.")
    source.add_argument("--text", type=str, help="Requirement text.")
    parser.add_argument(
        "--name",
        type=str,
        help="Short human-readable requirement name used for the run folder.",
    )
    source.add_argument(
        "--interactive",
        action="store_true",
        help="Ask for requirement text step by step in the terminal.",
    )
    return parser.parse_args()


def prompt_for_requirement_name() -> str:
    """Ask the user for a short requirement name."""
    print("QA Multi-Agent Workflow")
    print("Step 1: Enter a short requirement name.")
    print()
    while True:
        name = input("> ").strip()
        if name:
            return name
        print("Please enter a short name.")


def prompt_for_requirement_text() -> str:
    """Ask the user for requirement text in a small guided terminal flow."""
    print("Step 2: Paste your software requirement or user story.")
    print("Tip: Blank lines are allowed.")
    print("When you are finished, type END on a new line and press Enter.")
    print()

    lines: list[str] = []
    while True:
        line = input("> ")
        if line.strip().upper() in {"END", "/END", "DONE"}:
            break
        lines.append(line)

    requirement_text = "\n".join(lines).strip()
    if not requirement_text:
        raise ValueError("Requirement text is required.")

    print()
    print("Step 3: Review your requirement.")
    print("-" * 60)
    print(requirement_text)
    print("-" * 60)
    while True:
        answer = input("Run agents with this requirement? [Y/n]: ").strip().lower()
        if answer in {"", "y", "yes"}:
            break
        if answer in {"n", "no"}:
            raise KeyboardInterrupt("Run cancelled by user.")
        print("Please enter Y to run or n to cancel.")

    print()
    print("Step 4: Running QA Lead Agent and specialist agents...")
    return requirement_text


def resolve_requirement_name(args: argparse.Namespace) -> str | None:
    """Resolve an optional requirement name from CLI args or interactive prompt."""
    if args.name:
        return args.name
    if not args.text and not args.input:
        return prompt_for_requirement_name()
    return None


def resolve_requirement_text(args: argparse.Namespace) -> str:
    """Resolve requirement text from CLI args or interactive prompt."""
    if args.text:
        return args.text
    if args.input:
        return args.input.read_text(encoding="utf-8")
    return prompt_for_requirement_text()


def main() -> int:
    args = parse_args()
    requirement_name = resolve_requirement_name(args)
    requirement_text = resolve_requirement_text(args)
    settings = load_settings(PROJECT_ROOT)
    result = QAWorkflow(settings=settings).run(
        requirement_text, requirement_name=requirement_name
    )
    print("Step 5: Done.")
    print(f"Run Name: {result['run_id']}")
    print(f"Output directory: {result['run_dir']}")
    print(f"Final report: {result['run_dir'] / 'final_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
