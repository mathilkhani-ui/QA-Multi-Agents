# QA Multi-Agent Project

Local Python MVP for a QA multi-agent assistant inspired by Google ADK concepts from the 5-Day AI Agents Intensive Course.

The system takes a software requirement or user story and generates requirement analysis, a shared test plan, generic test cases, test data, automation classification, Gherkin scenarios, Jira/Xray draft output, and a deterministic QA review report.

The first MVP is safe by design:

- Runs locally from VS Code on Windows.
- Uses `LLM_PROVIDER=mock` by default.
- Does not require Docker.
- Does not call Jira, Xray, GitLab, databases, or external systems.
- Uses draft/mock tools for future write actions.
- Keeps secrets in `.env`, which is ignored by Git.

## Architecture

The ADK-style root agent metadata is defined in:

```text
src/qa_multi_agent/agents/qa_lead_agent.py
```

```python
ROOT_AGENT_INSTRUCTION = """
You are the QA Lead Agent for a local QA multi-agent system.

Analyze the user's requirement, coordinate specialist QA capabilities, and
produce a safe local QA package containing requirement analysis, a test plan,
Gherkin test scenarios with child test cases, test data, automation readiness,
Jira/Xray drafts, and QA evaluation.

Use one generic Test Agent for test scenario and test case generation. Do not
create separate Android, PWA/Web, or API test-generation agents. The execution
buckets are Android Test Execution, PWA Test Execution, and API Test Execution;
they are draft execution buckets that require human assignment.

Never call real Jira, Xray, GitLab, database, or external write APIs in the MVP.
Use local draft tools and require human approval before any future write action.
Never print, log, or store API keys or secrets.
""".strip()

root_agent = Agent(
    model="gemini-2.5-flash",
    name="qa_lead_agent",
    description=(
        "Root QA Lead Agent that coordinates requirement analysis, test planning, "
        "Gherkin test generation, draft Jira/Xray output, and deterministic QA review."
    ),
    instruction=ROOT_AGENT_INSTRUCTION,
    tools=[
        Tool(
            name="parse_requirement_text",
            description="Extract feature summary, fields, business rules, risks, assumptions, and questions.",
        ),
        Tool(
            name="detect_platforms",
            description="Detect target platforms while excluding iOS by project preference.",
        ),
        Tool(
            name="generate_test_case_id",
            description="Generate stable QA test case IDs.",
        ),
        Tool(
            name="classify_test_type",
            description="Classify a test case as functional, negative, boundary, UI, API, security, integration, or regression.",
        ),
        Tool(
            name="classify_automation_candidate",
            description="Classify automation readiness after human execution assignment.",
        ),
        Tool(
            name="validate_qa_output",
            description="Validate the final QA output structure.",
        ),
        Tool(
            name="render_markdown_report",
            description="Render final QA output as Markdown.",
        ),
        Tool(
            name="render_json_output",
            description="Render final QA output as JSON-compatible data.",
        ),
        Tool(
            name="request_human_approval",
            description="Create a human approval request before any future write action.",
        ),
        Tool(
            name="create_jira_issue_draft",
            description="Create a local-only Jira issue draft without calling Jira APIs.",
        ),
        Tool(
            name="create_xray_test_plan_draft",
            description="Create a local-only Xray Test Plan draft.",
        ),
        Tool(
            name="create_xray_test_execution_draft",
            description="Create local-only Android, PWA, and API Test Execution draft buckets.",
        ),
        Tool(
            name="trigger_gitlab_pipeline_draft",
            description="Create a local-only GitLab pipeline trigger draft without calling GitLab.",
        ),
    ],
)
```

Note: `model="gemini-2.5-flash"` is the ADK-style target model metadata for
future native ADK usage. The local MVP still runs with `LLM_PROVIDER=mock` by
default unless you explicitly configure Gemini or OpenAI in `.env`.

```text
QA Lead Agent
├── Requirement Analysis Agent
├── Test Plan Agent
├── Test Agent
├── Test Data Agent
├── Automation Strategy Agent
├── Jira/Xray Draft Agent
└── QA Review & Evaluation Agent

Human review assigns generated tests into:
├── Android Test Execution
├── PWA Test Execution
└── API Test Execution

Local services
├── LLM provider abstraction: Mock, Gemini, OpenAI
├── Tools: parsing, IDs, classification, rendering, validation, approval, drafts
├── SessionService: local session, events, state
├── MemoryService: JSON-backed preferences, no secrets
├── Observability: logs, traces, metrics
└── DeterministicEvaluator: no LLM-as-judge required
```

## Project Structure

```text
qa_multi_agent_project/
├── README.md
├── LICENSE
├── .env.example
├── .gitignore
├── requirements.txt
├── .github/workflows/ci.yml
├── logs/.gitkeep
├── runs/.gitkeep
├── memory/default_memory.json
├── scripts/run_qa_workflow.py
├── scripts/smoke_test.py
├── tests/
└── src/qa_multi_agent/
```

## Windows Setup

From PowerShell:

```bash
cd "D:\QA Agent\qa_multi_agent_project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If `python` is not available on your Windows machine, try:

```bash
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3 -m pip install --upgrade pip
py -3 -m pip install -r requirements.txt
```

## Environment Configuration

Create a local `.env` from the example:

```bash
Copy-Item .env.example .env
```

For the first MVP, keep:

```bash
LLM_PROVIDER=mock
MODEL_NAME=mock-qa-agent
```

Only add real provider keys locally when you intentionally want external LLM calls:

```bash
LLM_PROVIDER=gemini
GOOGLE_API_KEY=your-local-key
```

or:

```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=your-local-key
```

Never commit `.env`.

## Run With Mock Provider

From the project root:

```bash
python scripts/run_qa_workflow.py
```

The CLI will ask you for a short requirement name, then your requirement text, review it, and confirm before the agents run.
Blank lines are allowed. To finish the requirement input, type `END` on a new line.
If you use the same requirement name again, the workflow reuses the same run folder and overwrites the previous report files there.

Or pass the requirement directly:

```bash
python scripts/run_qa_workflow.py --name "Dynamic Fee Calculation" --text "As a user, I want the fee to be calculated dynamically after I stop typing."
```

## Run In Browser

From the project root:

```bash
python scripts/run_browser_app.py
```

The browser app opens at `http://127.0.0.1:8000`, asks for a requirement name
and requirement text, then renders the generated QA report in the browser.
Use the same requirement name again if you want to revise the same output folder.

Each run creates:

```text
runs/<run_id>/final_report.md
runs/<run_id>/final_output.json
runs/<run_id>/trace.json
runs/<run_id>/metrics.json
```

## Smoke Test

```bash
$env:LLM_PROVIDER = "mock"
python scripts/smoke_test.py
```

Expected result:

```text
SMOKE TEST PASSED
```

## Run Tests

```bash
python -m pytest
```

## Quality Tools

```bash
python -m black src tests scripts
python -m ruff check src tests scripts
python -m pytest
```

## GitHub Actions CI

The workflow in `.github/workflows/ci.yml` runs on push and pull request. It:

- Sets up Python.
- Installs dependencies.
- Runs the smoke test with `LLM_PROVIDER=mock`.
- Runs unit tests.
- Runs Ruff.

It does not require Gemini or OpenAI API keys.

## GitHub Safety

Ignored by default:

- `.env`
- virtual environments
- Python cache folders
- `runs/*` except `runs/.gitkeep`
- `logs/*` except `logs/.gitkeep`
- local database and temporary files
- secret-like files such as `*.pem`, `*.key`, and `*.secret`

The MVP draft tools do not call external APIs. They return local draft payloads with `requires_approval=true`.

## Push To GitHub

```bash
git init
git add .
git commit -m "Initial QA multi-agent MVP"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

Before pushing, check:

```bash
git status --short
git check-ignore .env
git check-ignore runs/example-output
git check-ignore logs/agent.log
```

## Output Sections

The final Markdown report includes:

1. Feature Summary
2. Requirement Analysis
3. Assumptions
4. Open Questions
5. Risks
6. Test Plan
7. Test Scenarios and Test Cases
8. Test Data
9. Automation Candidate Matrix
10. Jira/Xray Drafts
11. QA Review and Evaluation
12. Metrics Summary

The `Test Scenarios and Test Cases` section is hierarchical:

```text
Test Scenario
`-- Child Test Case
```

Only child test cases are rendered as Gherkin blocks inside this section. Parent
test scenarios are plain grouping records with an ID, title, and description.
Each child test case gets its own case-specific `Feature:` line.

## Future Extensions

- Enable real Gemini/GPT/Claude runtime providers beyond the default mock mode.
- Add ADK-native agents.
- Add MCP toolsets.
- Add Jira read-only integration.
- Add Xray draft import.
- Add approval-based Jira/Xray write tools.
- Add GitLab CI/CD integration.
- Add persistent database for sessions and memory.
- Add LLM-as-a-judge evaluation.
- Add A2A protocol when agents are deployed as independent services.
- Add production observability with logs, traces, metrics, and dashboards.
