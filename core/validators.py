from __future__ import annotations

from core.schemas import AccountingDecision, ParsedRequirement, ValidationResult



def validate_workflow(parsed_requirement: ParsedRequirement, decision: AccountingDecision, knowledge_base: dict) -> ValidationResult:
    messages: list[str] = []
    status = "success"

    if len(decision.journal_lines) != 2:
        status = "warning"
        messages.append("Expected exactly two journal lines in the MVP rule model.")

    sides = {line.side for line in decision.journal_lines}
    if sides != {"debit", "credit"}:
        status = "warning"
        messages.append("Journal entry should contain one debit and one credit line.")

    oracle_structures = knowledge_base["oracle_structures"]
    source_systems = oracle_structures.get("source_systems", {})
    if parsed_requirement.source_system not in source_systems:
        status = "warning"
        messages.append("Selected source system is not defined in the Oracle structures knowledge base.")

    event_classes = oracle_structures.get("event_classes", {})
    if decision.event_class not in event_classes:
        status = "warning"
        messages.append("Derived event class is not defined in the Oracle structures knowledge base.")

    if not messages:
        messages.append("Validation checks passed for schema, accounting shape, and Oracle mappings.")

    return ValidationResult(status=status, messages=messages)
