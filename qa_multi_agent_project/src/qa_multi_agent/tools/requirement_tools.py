"""Requirement parsing and platform detection tools."""

from __future__ import annotations

import re
from typing import Any


def parse_requirement_text(requirement_text: str) -> dict[str, Any]:
    """Extract useful QA facts from free-form requirement text."""
    text = requirement_text.strip()
    lower = text.lower()
    profile = build_requirement_profile(text)
    actors = ["user"] if "user" in lower else ["customer"]
    validations = []
    if any(term in lower for term in ["amount", "fee", "code", "id", "required", "*"]):
        validations.append(
            "Required fields and formatted identifiers must be validated before submission."
        )
    if "fee" in lower:
        validations.append(
            "Fee value and fee loading/error states must be visible and accurate."
        )
    if any(
        term in lower for term in ["fails", "failure", "not established", "not valid"]
    ):
        validations.append(
            "Failure handling must be explicit and must not create unintended blocking."
        )

    acceptance_criteria = profile["acceptance_criteria"] or [
        "Primary user goal is achievable.",
        "Required fields and validations behave according to the requirement.",
        "Positive, negative, boundary, and regression behavior is defined.",
    ]

    dependencies = []
    if any(term in lower for term in ["backend", "system", "api", "taxpayers"]):
        dependencies.append("Backend/API availability and contract stability.")
    if "taxpayers" in lower:
        dependencies.append(
            "Taxpayers System connection and Economic Code validation service."
        )
    if profile["fields"]:
        dependencies.append(
            "Design specification for dynamic field visibility and required fields."
        )

    return {
        "raw_text": text,
        "feature_summary": _first_sentence(text),
        "business_goal": _extract_business_goal(text, profile),
        "actors": actors,
        "acceptance_criteria": acceptance_criteria,
        "business_rules": _business_rules(profile),
        "validations": validations,
        "platforms": detect_platforms(text),
        "dependencies": dependencies,
        "assumptions": _assumptions(profile),
        "risks": _risks(profile),
        "open_questions": _open_questions(profile),
        "extracted_fields": profile["fields"],
        "entity_types": profile["entity_types"],
        "primary_object": profile["primary_object"],
        "external_systems": profile["external_systems"],
    }


def build_requirement_profile(requirement_text: str) -> dict[str, Any]:
    """Build a small deterministic profile that agents can reuse."""
    text = requirement_text.strip()
    lower = text.lower()
    lines = [line.strip() for line in text.splitlines()]
    non_empty_lines = [line for line in lines if line]
    fields = _extract_fields(non_empty_lines)
    entity_types = _extract_entity_types(non_empty_lines)
    acceptance_criteria = [
        line.rstrip(".") + "."
        for line in non_empty_lines
        if line.lower().startswith(("when ", "until ", "then ", "given "))
    ]
    external_systems = []
    if "taxpayers system" in lower:
        external_systems.append("Taxpayers System")
    if "backend" in lower:
        external_systems.append("Backend")
    primary_object = _primary_object(lower)
    return {
        "feature_summary": _first_sentence(text),
        "primary_object": primary_object,
        "fields": fields,
        "entity_types": entity_types,
        "acceptance_criteria": acceptance_criteria,
        "external_systems": external_systems,
        "has_fee": "fee" in lower or "کارمزد" in lower,
        "has_submit": "submit" in lower,
        "has_dynamic_fields": bool(entity_types) or "fields must change" in lower,
        "has_required_fields": "*" in text or "required field" in lower,
    }


def detect_platforms(requirement_text: str) -> dict[str, bool]:
    """Detect target QA platforms while respecting the MVP preference of no iOS."""
    lower = requirement_text.lower()
    return {
        "Android": True if "ios" not in lower else "android" in lower,
        "PWA/Web": (
            True
            if "ios" not in lower
            else any(term in lower for term in ["web", "pwa"])
        ),
        "Backend/API": True,
        "iOS": False,
    }


def _first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return parts[0] if parts and parts[0] else text.strip()


def _extract_business_goal(text: str, profile: dict[str, Any]) -> str:
    match = re.search(r"so that\s+(.*?)(?:\.|$)", text, flags=re.IGNORECASE)
    if match:
        return match.group(1).strip().capitalize()
    primary_object = profile.get("primary_object", "feature")
    external_systems = profile.get("external_systems", [])
    if external_systems:
        system_phrase = _natural_join(external_systems)
        verb = "is" if len(external_systems) == 1 else "are"
        return (
            f"Help the user complete the {primary_object} flow with clear feedback "
            f"and dependable handling when {system_phrase} {verb} involved."
        )
    return f"Help the user complete the {primary_object} flow with clear feedback and predictable validation."


def _extract_fields(lines: list[str]) -> list[str]:
    excluded = {
        "fields:",
        "acceptance criteria:",
        "individual",
        "legal entity",
        "partnership",
        "foreign nationals",
    }
    fields = []
    for line in lines:
        normalized = line.lower().strip()
        if normalized in excluded:
            continue
        if normalized.startswith(("when ", "until ", "then ", "given ", "as a user")):
            continue
        if len(line) > 80 or line.endswith("."):
            continue
        if line.endswith("*") or any(
            term in normalized for term in [" code", " id", "name"]
        ):
            fields.append(line.rstrip("*").strip())
    return list(dict.fromkeys(fields))


def _extract_entity_types(lines: list[str]) -> list[str]:
    known_types = ["Individual", "Legal Entity", "Partnership", "Foreign Nationals"]
    found = []
    joined = "\n".join(lines).lower()
    for entity_type in known_types:
        if entity_type.lower() in joined:
            found.append(entity_type)
    return found


def _primary_object(lower_text: str) -> str:
    if "counterparty" in lower_text:
        return "counterparty"
    if "invoice" in lower_text:
        return "sales invoice"
    if "fee" in lower_text:
        return "fee calculation"
    if "transfer" in lower_text:
        return "transfer"
    return "feature"


def _business_rules(profile: dict[str, Any]) -> list[str]:
    rules = []
    primary_object = profile["primary_object"]
    rules.append(
        f"The {primary_object} flow should match the approved requirement and design without leaving stale or misleading values behind."
    )
    rules.append(
        "Submission should remain blocked until the required fields for the current path are complete."
    )
    if profile["entity_types"]:
        rules.append(
            "When the user switches type, the visible fields should update to match "
            + _natural_join(profile["entity_types"])
            + ", and any no-longer-relevant values should be handled according to the design."
        )
    if profile["external_systems"]:
        rules.append(
            "External-system checks should finish with a clear success or failure state before the record is finalized."
        )
    return rules


def _assumptions(profile: dict[str, Any]) -> list[str]:
    assumptions = [
        "The current design is the best available source for field labels, visibility, and required markers.",
        "Any missing validation detail will be confirmed during QA review instead of being guessed.",
    ]
    if profile["external_systems"]:
        assumptions.append(
            "External-system responses can be simulated safely in QA when the live service is unavailable."
        )
    if profile["fields"]:
        assumptions.append(
            "Field-level validation rules can be clarified for the listed fields if the requirement does not spell them out."
        )
    return assumptions


def _risks(profile: dict[str, Any]) -> list[str]:
    risks = [
        "If the requirement leaves validation details open, different platforms may end up behaving differently.",
        "A mismatch between design and implementation can expose the wrong fields or keep obsolete values on screen.",
    ]
    if profile["external_systems"]:
        risks.append(
            "An unavailable external system can delay final submission or hide the real failure path."
        )
    if profile["entity_types"]:
        risks.append(
            "Dynamic field switching can preserve stale values from a previous type if the clearing rules are not explicit."
        )
    return risks


def _open_questions(profile: dict[str, Any]) -> list[str]:
    questions = [
        "Which field-level rules are mandatory, and which ones are only implied by the design?",
        "What success and failure messages should the user actually see?",
    ]
    if profile["entity_types"]:
        questions.append(
            "When the user changes type, which values should be cleared, retained, or revalidated?"
        )
    if profile["external_systems"]:
        questions.append(
            "What timeout, retry, or fallback behavior is expected when external-system checks fail?"
        )
    if profile["fields"]:
        questions.append(
            "Are there any format, length, or cross-field dependencies for the listed fields?"
        )
    return questions


def _natural_join(items: list[str]) -> str:
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"
