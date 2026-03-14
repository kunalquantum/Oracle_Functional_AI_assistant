from __future__ import annotations

from core.parser import parse_requirement
from core.schemas import RequirementInput, WorkflowResult
from core.validators import validate_workflow
from generators.oracle_generator import generate_oracle_output
from knowledge_base.loader import load_knowledge_base
from rule_engine.engine import evaluate_accounting_rule



def run_workflow(requirement: RequirementInput) -> WorkflowResult:
    knowledge_base = load_knowledge_base()
    parsed_requirement = parse_requirement(requirement, knowledge_base)
    accounting_decision = evaluate_accounting_rule(parsed_requirement, knowledge_base)
    validation = validate_workflow(parsed_requirement, accounting_decision, knowledge_base)
    oracle_output = generate_oracle_output(
        requirement=requirement,
        parsed_requirement=parsed_requirement,
        decision=accounting_decision,
        validation=validation,
        knowledge_base=knowledge_base,
    )

    return WorkflowResult(
        parsed_requirement=parsed_requirement,
        accounting_decision=accounting_decision,
        oracle_output=oracle_output,
        validation=validation,
    )
