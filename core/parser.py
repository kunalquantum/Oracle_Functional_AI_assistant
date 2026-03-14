from __future__ import annotations

from core.schemas import ParsedRequirement, RequirementInput



def parse_requirement(requirement: RequirementInput, knowledge_base: dict) -> ParsedRequirement:
    transaction_meta = knowledge_base["transaction_types"].get(requirement.transaction_type, {})
    requirement_text = requirement.requirement_text.lower()

    debit_hint = "bank account" if "bank" in requirement_text or "cash" in requirement_text else None
    credit_hint = "tuition revenue" if "revenue" in requirement_text else None

    assumptions = []
    if requirement.recognition_timing == "deferred":
        assumptions.append("Revenue recognition will occur in a later accounting event.")
    elif "defer" in requirement_text:
        assumptions.append("Requirement text suggests deferred revenue handling.")

    return ParsedRequirement(
        transaction_type=requirement.transaction_type,
        event_type=requirement.event_type,
        source_system=requirement.source_system,
        recognition_timing=requirement.recognition_timing,
        debit_hint=debit_hint,
        credit_hint=credit_hint,
        accounting_intent=transaction_meta.get("accounting_intent", []),
        assumptions=assumptions,
        confidence=0.98,
    )
