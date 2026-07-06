from qa_multi_agent.session.session_service import SessionService


def test_session_service_create_event_and_state() -> None:
    service = SessionService()
    session = service.create_session(user_id="qa_user")

    service.add_event(session.session_id, "started", {"ok": True})
    state = service.update_state(session.session_id, {"platform": "Android"})

    assert session.user_id == "qa_user"
    assert len(session.events) == 1
    assert state["platform"] == "Android"
    assert service.get_state(session.session_id)["platform"] == "Android"
