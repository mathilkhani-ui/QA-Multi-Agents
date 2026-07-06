from pathlib import Path
from shutil import rmtree
from uuid import uuid4

from qa_multi_agent.session.memory_service import MemoryService


def _memory_path(base_dir: Path) -> Path:
    path = base_dir / f"{uuid4().hex}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def test_memory_service_search_and_update() -> None:
    temp_dir = Path.cwd() / "runs" / "test_memory" / uuid4().hex
    try:
        memory_path = _memory_path(temp_dir)
        service = MemoryService(memory_path)
        service.save(
            {"preferences": {"platforms": ["Android", "PWA/Web", "Backend/API"]}}
        )

        results = service.search("Android")
        updated = service.update_preferences({"ci_cd_context": "GitLab"})

        assert results
        assert updated["preferences"]["ci_cd_context"] == "GitLab"
    finally:
        rmtree(temp_dir, ignore_errors=True)


def test_memory_service_rejects_secret_like_content() -> None:
    temp_dir = Path.cwd() / "runs" / "test_memory" / uuid4().hex
    try:
        service = MemoryService(_memory_path(temp_dir))

        try:
            service.save({"api_key": "should-not-be-stored"})
        except ValueError as exc:
            assert "secret" in str(exc).lower()
        else:
            raise AssertionError("Expected secret-like memory to be rejected")
    finally:
        rmtree(temp_dir, ignore_errors=True)
