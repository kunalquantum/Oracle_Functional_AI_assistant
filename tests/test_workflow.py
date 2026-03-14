from core.schemas import RequirementInput
from core.workflow import run_workflow



def test_tuition_payment_workflow():
    result = run_workflow(
        RequirementInput(
            requirement_text="When a student pays tuition, record bank and recognize revenue.",
            transaction_type="tuition_payment",
            source_system="student_portal",
            event_type="payment_received",
            recognition_timing="immediate",
            ledger_name="University Primary Ledger",
            currency="GBP",
        )
    )

    debit_line = next(line for line in result.accounting_decision.journal_lines if line.side == "debit")
    credit_line = next(line for line in result.accounting_decision.journal_lines if line.side == "credit")

    assert debit_line.account_code == "bank_account"
    assert credit_line.account_code == "tuition_revenue"
    assert result.validation.status == "success"
