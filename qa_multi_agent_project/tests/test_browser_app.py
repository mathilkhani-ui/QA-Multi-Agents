from pathlib import Path
from io import BytesIO

from qa_multi_agent.config import Settings
from qa_multi_agent.web.browser_app import create_browser_app, render_home_page


def test_render_home_page_contains_browser_form() -> None:
    html = render_home_page(requirement_name="Counterparty changes")

    assert '<form method="post">' in html
    assert "Requirement Name" in html
    assert "Requirement Text" in html
    assert "Counterparty changes" in html


def test_browser_wsgi_get_request_returns_html() -> None:
    settings = Settings(
        project_root=Path.cwd(),
        llm_provider="mock",
        model_name="mock-qa-agent",
        runs_dir=Path.cwd() / "runs",
        logs_dir=Path.cwd() / "logs",
        memory_path=Path.cwd() / "memory" / "default_memory.json",
    )
    app = create_browser_app(settings)
    status_holder: dict[str, str] = {}
    headers_holder: dict[str, list[tuple[str, str]]] = {}

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        status_holder["status"] = status
        headers_holder["headers"] = headers

    environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/", "wsgi.input": BytesIO(b"")}
    body = b"".join(app(environ, start_response)).decode("utf-8")

    assert status_holder["status"] == "200 OK"
    assert any(header[0] == "Content-Type" for header in headers_holder["headers"])
    assert "QA Multi-Agent Browser" in body
