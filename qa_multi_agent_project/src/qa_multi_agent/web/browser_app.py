"""Minimal local browser UI for the QA workflow."""

from __future__ import annotations

import html
import threading
import webbrowser
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, make_server

from qa_multi_agent.config import Settings, load_settings
from qa_multi_agent.workflow.qa_workflow import QAWorkflow


def render_home_page(
    *,
    requirement_name: str = "",
    requirement_text: str = "",
    error_message: str | None = None,
    result_block: str | None = None,
) -> str:
    """Render the browser UI."""
    error_html = ""
    if error_message:
        error_html = f'<div class="alert error">{html.escape(error_message)}</div>'
    result_html = result_block or ""
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>QA Multi-Agent Browser</title>
    <style>
      :root {{
        color-scheme: light;
        --bg: #f6f7fb;
        --panel: #ffffff;
        --border: #d9dce7;
        --text: #1c2430;
        --muted: #5e6778;
        --accent: #1e5eff;
        --error-bg: #fff1f1;
        --error-text: #9b1c1c;
      }}
      body {{
        margin: 0;
        font-family: Arial, Helvetica, sans-serif;
        background: var(--bg);
        color: var(--text);
      }}
      .wrap {{
        max-width: 1120px;
        margin: 0 auto;
        padding: 24px;
      }}
      .hero {{
        margin-bottom: 20px;
      }}
      .hero h1 {{
        margin: 0 0 8px;
        font-size: 28px;
      }}
      .hero p {{
        margin: 0;
        color: var(--muted);
      }}
      .grid {{
        display: grid;
        grid-template-columns: 360px 1fr;
        gap: 20px;
      }}
      .panel {{
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 18px;
        box-shadow: 0 1px 4px rgba(16, 24, 40, 0.06);
      }}
      label {{
        display: block;
        font-weight: 600;
        margin: 0 0 6px;
      }}
      input, textarea {{
        width: 100%;
        box-sizing: border-box;
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 10px 12px;
        font: inherit;
        background: #fff;
      }}
      textarea {{
        min-height: 420px;
        resize: vertical;
      }}
      .field {{
        margin-bottom: 14px;
      }}
      .button {{
        display: inline-block;
        border: 0;
        border-radius: 8px;
        padding: 10px 14px;
        background: var(--accent);
        color: #fff;
        font-weight: 700;
        cursor: pointer;
      }}
      .hint {{
        color: var(--muted);
        font-size: 13px;
        line-height: 1.45;
      }}
      .alert {{
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 14px;
      }}
      .error {{
        background: var(--error-bg);
        color: var(--error-text);
      }}
      .result h2, .result h3 {{
        margin-top: 0;
      }}
      .meta {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
      }}
      .meta div {{
        background: #f8f9fc;
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 10px 12px;
      }}
      .meta strong {{
        display: block;
        margin-bottom: 4px;
      }}
      pre {{
        white-space: pre-wrap;
        word-break: break-word;
        background: #fbfcff;
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 14px;
        overflow: auto;
      }}
      @media (max-width: 960px) {{
        .grid {{
          grid-template-columns: 1fr;
        }}
      }}
    </style>
  </head>
  <body>
    <div class="wrap">
      <div class="hero">
        <h1>QA Multi-Agent Browser</h1>
        <p>Paste a requirement, run the workflow locally, and review the report in the browser.</p>
      </div>
      {error_html}
      <div class="grid">
        <div class="panel">
          <form method="post">
            <div class="field">
              <label for="requirement_name">Requirement Name</label>
              <input
                id="requirement_name"
                name="requirement_name"
                type="text"
                value="{html.escape(requirement_name)}"
                placeholder="Counterparty Changes"
              />
            </div>
            <div class="field">
              <label for="requirement_text">Requirement Text</label>
              <textarea
                id="requirement_text"
                name="requirement_text"
                placeholder="Paste the requirement or user story here...">{html.escape(requirement_text)}</textarea>
            </div>
            <button class="button" type="submit">Run QA Workflow</button>
          </form>
          <p class="hint">
            Use the same requirement name again to revise the same output folder.
            The workflow stays local and does not call Jira, Xray, or external write APIs.
          </p>
        </div>
        <div class="panel result">
          {result_html}
        </div>
      </div>
    </div>
  </body>
</html>
"""


def render_result_block(result: dict[str, Any], report_text: str) -> str:
    """Render a compact run summary and the final report text."""
    output = result.get("output", {})
    review = output.get("qa_review", {})
    scores = review.get("scores", {})
    run_dir = result.get("run_dir")
    run_id = result.get("run_id", "")
    metrics = result.get("metrics", {})
    report_html = html.escape(report_text)
    return f"""
<h2>Run Result</h2>
<div class="meta">
  <div><strong>Run Name</strong>{html.escape(str(run_id))}</div>
  <div><strong>Output Folder</strong>{html.escape(str(run_dir))}</div>
  <div><strong>Generated Test Cases</strong>{html.escape(str(metrics.get('generated_test_cases', 0)))}</div>
  <div><strong>Automation Candidates</strong>{html.escape(str(metrics.get('automation_candidates', 0)))}</div>
</div>
<div class="meta">
  <div><strong>Requirement Coverage</strong>{html.escape(str(scores.get('requirement_coverage', 'n/a')))}</div>
  <div><strong>Platform Coverage</strong>{html.escape(str(scores.get('platform_coverage', 'n/a')))}</div>
  <div><strong>Automation Readiness</strong>{html.escape(str(scores.get('automation_readiness', 'n/a')))}</div>
  <div><strong>Xray/Gherkin Readiness</strong>{html.escape(str(scores.get('xray_gherkin_readiness', 'n/a')))}</div>
</div>
<h3>Final Report</h3>
<pre>{report_html}</pre>
"""


def create_browser_app(
    settings: Settings | None = None,
) -> Callable[[dict, Callable[..., Any]], list[bytes]]:
    """Create a tiny WSGI app for the browser workflow."""
    runtime_settings = settings or load_settings()
    workflow = QAWorkflow(settings=runtime_settings)

    def app(environ: dict, start_response: Callable[..., Any]) -> list[bytes]:
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/")
        if path != "/":
            start_response(
                "404 Not Found", [("Content-Type", "text/plain; charset=utf-8")]
            )
            return [b"Not found"]

        if method == "GET":
            body = render_home_page()
            start_response(
                "200 OK",
                [("Content-Type", "text/html; charset=utf-8")],
            )
            return [body.encode("utf-8")]

        if method != "POST":
            start_response(
                "405 Method Not Allowed",
                [("Content-Type", "text/plain; charset=utf-8")],
            )
            return [b"Method not allowed"]

        try:
            size = int(environ.get("CONTENT_LENGTH") or "0")
        except ValueError:
            size = 0
        raw_body = environ.get("wsgi.input").read(size).decode("utf-8") if size else ""
        form = parse_qs(raw_body)
        requirement_name = form.get("requirement_name", [""])[0].strip()
        requirement_text = form.get("requirement_text", [""])[0].strip()
        if not requirement_text:
            body = render_home_page(
                requirement_name=requirement_name,
                requirement_text=requirement_text,
                error_message="Requirement text is required.",
            )
            start_response(
                "400 Bad Request",
                [("Content-Type", "text/html; charset=utf-8")],
            )
            return [body.encode("utf-8")]

        try:
            result = workflow.run(
                requirement_text,
                requirement_name=requirement_name or None,
            )
            report_path = Path(result["run_dir"]) / "final_report.md"
            report_text = report_path.read_text(encoding="utf-8")
            result_block = render_result_block(result, report_text)
            body = render_home_page(
                requirement_name=requirement_name,
                requirement_text=requirement_text,
                result_block=result_block,
            )
            start_response(
                "200 OK",
                [("Content-Type", "text/html; charset=utf-8")],
            )
            return [body.encode("utf-8")]
        except Exception as exc:  # pragma: no cover - browser-facing error path
            body = render_home_page(
                requirement_name=requirement_name,
                requirement_text=requirement_text,
                error_message=f"Workflow failed: {exc}",
            )
            start_response(
                "500 Internal Server Error",
                [("Content-Type", "text/html; charset=utf-8")],
            )
            return [body.encode("utf-8")]

    return app


def run_browser_app(
    *,
    host: str = "127.0.0.1",
    port: int = 8000,
    auto_open: bool = True,
    settings: Settings | None = None,
) -> None:
    """Run the browser app locally and optionally open it in the default browser."""
    url = f"http://{host}:{port}"
    if auto_open:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    class QuietHandler(WSGIRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
            return

    with make_server(
        host, port, create_browser_app(settings=settings), handler_class=QuietHandler
    ) as server:
        print("QA Multi-Agent Browser")
        print(f"Open: {url}")
        print("Press Ctrl+C to stop.")
        server.serve_forever()
