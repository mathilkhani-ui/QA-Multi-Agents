"""Test Data Agent."""

from __future__ import annotations

from qa_multi_agent.agents.base_agent import BaseAgent
from qa_multi_agent.models import AgentContext


class TestDataAgent(BaseAgent):
    """Generate safe local test data suggestions."""

    def _run(self, context: AgentContext) -> dict:
        analysis = context.state.get("requirement_analysis", {})
        fields = analysis.get("extracted_fields", [])
        entity_types = analysis.get("entity_types", [])
        primary_object = analysis.get("primary_object", "feature")
        field_text = ", ".join(fields) if fields else "required fields from the design"
        type_text = (
            ", ".join(entity_types) if entity_types else "available user-selected types"
        )
        return {
            "valid": [
                "Active authorized user.",
                f"Valid {primary_object} payload with all required fields.",
                f"Valid values for: {field_text}.",
            ],
            "invalid": [
                "Empty required field.",
                "Malformed identifier/code value.",
                "Unsupported characters in name fields.",
                "Invalid type selection.",
            ],
            "boundary": [
                "Minimum valid field length.",
                "Maximum valid field length.",
                "One character below minimum length.",
                "One character above maximum length.",
            ],
            "duplicate": [
                f"Repeated {primary_object} registration with identical payload.",
                "Duplicate identifier/code already registered.",
            ],
            "expired": [
                "Expired user session.",
                "Expired authorization token.",
                "Expired external-system validation response.",
            ],
            "missing_field": [
                f"Missing each required field from: {field_text}.",
                "Missing selected type.",
                "Missing external-system validation result.",
            ],
            "role_based": [
                "Standard authorized user.",
                f"User without permission to register {primary_object}.",
                f"User with read-only access to {primary_object}.",
                f"Type coverage: {type_text}.",
            ],
        }
