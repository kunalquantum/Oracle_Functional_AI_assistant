from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from core.schemas import RequirementInput
from core.workflow import run_workflow
from knowledge_base.loader import load_knowledge_base
from utils.flowchart import build_flow_mermaid


st.set_page_config(page_title="Oracle AI Consultant MVP", layout="wide")

knowledge_base = load_knowledge_base()
transaction_types = knowledge_base["transaction_types"]
source_systems = knowledge_base["oracle_structures"]["source_systems"]
ledger_defaults = knowledge_base["oracle_structures"]["ledger"]

st.title("Oracle Functional Consultant Workbench")
st.caption("Rule-driven Streamlit MVP for FAH, SLA, journal, and setup design.")

with st.sidebar:
    st.header("About")
    st.write("This version is deterministic and does not use an LLM.")
    st.write("Use the form to generate Oracle-style accounting outputs from guided inputs.")

left, right = st.columns([1, 1])

with left:
    st.subheader("Requirement Capture")

    transaction_type = st.selectbox(
        "Transaction Type",
        options=list(transaction_types.keys()),
        format_func=lambda value: transaction_types[value]["label"],
    )

    transaction_meta = transaction_types[transaction_type]
    default_source_system = transaction_meta["default_source_system"]

    source_system = st.selectbox(
        "Source System",
        options=list(source_systems.keys()),
        index=list(source_systems.keys()).index(default_source_system),
        format_func=lambda value: source_systems[value]["label"],
    )

    event_type = st.text_input(
        "Event Type",
        value=transaction_meta["default_event_type"],
        help="Use snake_case for consistency with the internal rule model.",
    )

    recognition_timing = st.selectbox(
        "Recognition Timing",
        options=["immediate", "deferred"],
        index=0,
    )

    requirement_text = st.text_area(
        "Business Requirement",
        value="When a student pays tuition via the portal, record the payment in bank and recognize tuition revenue.",
        height=140,
    )

    ledger_name = st.text_input("Ledger Name", value=ledger_defaults["default_name"])
    currency = st.text_input("Currency", value=ledger_defaults["currency"])

    generate = st.button("Generate Oracle Design", type="primary")

with right:
    st.subheader("Knowledge Base Snapshot")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Transaction": meta["label"],
                    "Source System": source_systems[meta["default_source_system"]]["label"],
                    "Event Class": meta["default_event_class"],
                    "Default Event Type": meta["default_event_type"],
                }
                for meta in transaction_types.values()
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

if generate:
    try:
        requirement = RequirementInput(
            requirement_text=requirement_text,
            transaction_type=transaction_type,
            source_system=source_system,
            event_type=event_type,
            recognition_timing=recognition_timing,
            ledger_name=ledger_name,
            currency=currency,
        )

        result = run_workflow(requirement)

        st.success("Oracle design generated successfully.")

        tab1, tab2, tab3, tab4, tab5 = st.tabs(
            ["Parsed Requirement", "Journal", "FAH / SLA", "Config Script", "Validation"]
        )

        with tab1:
            st.json(json.loads(result.parsed_requirement.model_dump_json()))
            st.markdown(
                "```mermaid\n"
                + build_flow_mermaid(
                    source_system_label=result.oracle_output.fah_setup["source_system"],
                    event_type_label=result.oracle_output.sla_setup["event_type"],
                    rule_id=result.accounting_decision.rule_id,
                )
                + "\n```"
            )

        with tab2:
            st.dataframe(
                pd.DataFrame([line.model_dump() for line in result.accounting_decision.journal_lines]),
                use_container_width=True,
                hide_index=True,
            )
            st.write("Rationale")
            for item in result.accounting_decision.rationale:
                st.write(f"- {item}")

        with tab3:
            fah_col, sla_col = st.columns(2)
            with fah_col:
                st.markdown("**FAH Setup**")
                st.json(result.oracle_output.fah_setup)
            with sla_col:
                st.markdown("**SLA Setup**")
                st.json(result.oracle_output.sla_setup)
            st.markdown("**Consultant Notes**")
            st.write(result.oracle_output.consultant_notes)

        with tab4:
            st.code(result.oracle_output.config_script, language="text")
            st.download_button(
                "Download Config Script",
                data=result.oracle_output.config_script,
                file_name="oracle_config_script.txt",
                mime="text/plain",
            )

        with tab5:
            st.write(f"Status: `{result.validation.status}`")
            for message in result.validation.messages:
                st.write(f"- {message}")
            st.markdown("**Assumptions**")
            for assumption in result.accounting_decision.assumptions:
                st.write(f"- {assumption}")

    except Exception as exc:
        st.error(str(exc))
