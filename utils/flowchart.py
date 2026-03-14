from __future__ import annotations



def build_flow_mermaid(source_system_label: str, event_type_label: str, rule_id: str) -> str:
    return f"""
flowchart TD
    A[{source_system_label}] --> B[Transaction Event]
    B --> C[FAH Transaction Object]
    C --> D[SLA {event_type_label}]
    D --> E[Journal Rule {rule_id}]
    E --> F[Ledger Posting]
""".strip()
