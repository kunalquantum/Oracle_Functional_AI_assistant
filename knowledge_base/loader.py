from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


BASE_DIR = Path(__file__).resolve().parent



def load_yaml(filename: str) -> dict[str, Any]:
    path = BASE_DIR / filename
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}



def load_knowledge_base() -> dict[str, Any]:
    return {
        "accounts": load_yaml("accounts.yaml").get("accounts", {}),
        "oracle_structures": load_yaml("oracle_structures.yaml"),
        "transaction_types": load_yaml("transaction_types.yaml").get("transaction_types", {}),
        "accounting_rules": load_yaml("accounting_rules.yaml").get("rules", []),
    }
