from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class RequirementInput(BaseModel):
    requirement_text: str = Field(min_length=5)
    transaction_type: str
    source_system: str
    event_type: str
    recognition_timing: str = "immediate"
    ledger_name: str
    currency: str


class ParsedRequirement(BaseModel):
    transaction_type: str
    event_type: str
    source_system: str
    recognition_timing: str
    debit_hint: str | None = None
    credit_hint: str | None = None
    accounting_intent: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    confidence: float = 1.0


class JournalLine(BaseModel):
    side: str
    account_code: str
    account_label: str
    account_type: str


class AccountingDecision(BaseModel):
    rule_id: str
    event_class: str
    event_type: str
    journal_lines: List[JournalLine]
    rationale: List[str]
    assumptions: List[str]


class OracleOutput(BaseModel):
    fah_setup: dict
    sla_setup: dict
    journal_entry: dict
    config_script: str
    consultant_notes: str


class ValidationResult(BaseModel):
    status: str
    messages: List[str]


class WorkflowResult(BaseModel):
    parsed_requirement: ParsedRequirement
    accounting_decision: AccountingDecision
    oracle_output: OracleOutput
    validation: ValidationResult
