from __future__ import annotations

from jinja2 import Template

from core.schemas import AccountingDecision, OracleOutput, ParsedRequirement, RequirementInput, ValidationResult


SCRIPT_TEMPLATE = Template(
    """CREATE_LEDGER
Name: {{ ledger_name }}
Currency: {{ currency }}
Chart of Accounts: {{ chart_of_accounts }}

CREATE_SOURCE_SYSTEM
Name: {{ source_system }}
Transaction Object: {{ transaction_object }}
Primary Key: {{ primary_key }}

CREATE_EVENT_CLASS
Name: {{ event_class }}

CREATE_EVENT_TYPE
Name: {{ event_type }}

CREATE_JOURNAL_RULE
Rule Id: {{ rule_id }}
Debit: {{ debit_label }}
Credit: {{ credit_label }}
"""
)



def generate_oracle_output(
    requirement: RequirementInput,
    parsed_requirement: ParsedRequirement,
    decision: AccountingDecision,
    validation: ValidationResult,
    knowledge_base: dict,
) -> OracleOutput:
    oracle_structures = knowledge_base["oracle_structures"]
    source_system = oracle_structures["source_systems"][parsed_requirement.source_system]
    ledger = oracle_structures["ledger"]
    event_class = oracle_structures["event_classes"][decision.event_class]
    debit_line = next(line for line in decision.journal_lines if line.side == "debit")
    credit_line = next(line for line in decision.journal_lines if line.side == "credit")

    fah_setup = {
        "ledger_name": requirement.ledger_name,
        "currency": requirement.currency,
        "source_system": source_system["label"],
        "transaction_object": source_system["transaction_object"],
        "primary_key": source_system["primary_key"],
    }

    sla_setup = {
        "event_class": event_class["label"],
        "event_type": decision.event_type.replace("_", " ").title(),
        "journal_rule_id": decision.rule_id,
        "accounting_method": "Accrual",
        "journal_line_rules": [
            f"Debit {debit_line.account_label}",
            f"Credit {credit_line.account_label}",
        ],
    }

    journal_entry = {
        "debit": debit_line.account_label,
        "credit": credit_line.account_label,
        "rationale": decision.rationale,
        "assumptions": decision.assumptions,
    }

    consultant_notes = (
        f"Requirement '{requirement.transaction_type}' is mapped to event class '{event_class['label']}' "
        f"from source '{source_system['label']}'. Validation status is '{validation.status}'."
    )

    config_script = SCRIPT_TEMPLATE.render(
        ledger_name=requirement.ledger_name,
        currency=requirement.currency,
        chart_of_accounts=ledger["chart_of_accounts"],
        source_system=source_system["label"],
        transaction_object=source_system["transaction_object"],
        primary_key=source_system["primary_key"],
        event_class=event_class["label"],
        event_type=decision.event_type.replace("_", " ").title(),
        rule_id=decision.rule_id,
        debit_label=debit_line.account_label,
        credit_label=credit_line.account_label,
    )

    return OracleOutput(
        fah_setup=fah_setup,
        sla_setup=sla_setup,
        journal_entry=journal_entry,
        config_script=config_script,
        consultant_notes=consultant_notes,
    )
