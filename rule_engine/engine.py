from __future__ import annotations

from core.schemas import AccountingDecision, JournalLine, ParsedRequirement



def evaluate_accounting_rule(parsed_requirement: ParsedRequirement, knowledge_base: dict) -> AccountingDecision:
    rules = knowledge_base["accounting_rules"]
    accounts = knowledge_base["accounts"]

    matched_rule = None
    for rule in rules:
        if (
            rule["transaction_type"] == parsed_requirement.transaction_type
            and rule["event_type"] == parsed_requirement.event_type
            and rule["recognition_timing"] == parsed_requirement.recognition_timing
        ):
            matched_rule = rule
            break

    if matched_rule is None:
        raise ValueError(
            f"No accounting rule found for transaction '{parsed_requirement.transaction_type}' "
            f"and event '{parsed_requirement.event_type}' with timing '{parsed_requirement.recognition_timing}'."
        )

    debit_account = accounts[matched_rule["debit_account"]]
    credit_account = accounts[matched_rule["credit_account"]]

    return AccountingDecision(
        rule_id=matched_rule["id"],
        event_class=matched_rule["event_class"],
        event_type=matched_rule["event_type"],
        journal_lines=[
            JournalLine(
                side="debit",
                account_code=matched_rule["debit_account"],
                account_label=debit_account["label"],
                account_type=debit_account["type"],
            ),
            JournalLine(
                side="credit",
                account_code=matched_rule["credit_account"],
                account_label=credit_account["label"],
                account_type=credit_account["type"],
            ),
        ],
        rationale=matched_rule["rationale"],
        assumptions=matched_rule["assumptions"] + parsed_requirement.assumptions,
    )
