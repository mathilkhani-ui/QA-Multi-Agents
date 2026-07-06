"""In-memory session service for local workflow runs."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from qa_multi_agent.models import utc_now_iso
from qa_multi_agent.session.session import Session


class SessionService:
    """Create, retrieve, and update local sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create_session(self, user_id: str = "local_user") -> Session:
        session = Session(session_id=str(uuid4()), user_id=user_id)
        self._sessions[session.session_id] = session
        return session

    def get_session(self, session_id: str) -> Session:
        try:
            return self._sessions[session_id]
        except KeyError as exc:
            raise KeyError(f"Session not found: {session_id}") from exc

    def add_event(
        self, session_id: str, event_type: str, payload: dict[str, Any]
    ) -> None:
        session = self.get_session(session_id)
        session.events.append(
            {
                "timestamp": utc_now_iso(),
                "event_type": event_type,
                "payload": payload,
            }
        )

    def update_state(self, session_id: str, updates: dict[str, Any]) -> dict[str, Any]:
        session = self.get_session(session_id)
        session.state.update(updates)
        return session.state

    def get_state(self, session_id: str) -> dict[str, Any]:
        return dict(self.get_session(session_id).state)
