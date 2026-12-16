"""Auto-generated ledger protobuf stubs — should be ignored by ignore_paths."""

from __future__ import annotations

LEDGER_SCHEMA_VERSION = "1.0.0"


def format_generated_ledger_key(tenant_id: str, entry_id: str) -> str:
    return f"{tenant_id}:{entry_id}:{LEDGER_SCHEMA_VERSION}"
