"""Fail-closed validation for AETHER v9.10 evidence-closure ledgers."""
from __future__ import annotations

ALLOWED = {"CLOSED", "OPEN", "NOT_RESOLVABLE"}
REQUIRED = {"id", "topic", "status", "finding", "basis", "claim_boundary", "next_action"}


def validate_ledger(ledger: dict) -> dict:
    if ledger.get("schema") != "aether.evidence_closure.v910":
        raise ValueError("unsupported evidence-closure schema")
    entries = ledger.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("entries must be a non-empty list")
    seen = set()
    counts = {status: 0 for status in ALLOWED}
    for entry in entries:
        missing = REQUIRED - set(entry)
        if missing:
            raise ValueError(f"entry missing fields: {sorted(missing)}")
        if not entry["id"] or entry["id"] in seen:
            raise ValueError("entry ids must be non-empty and unique")
        seen.add(entry["id"])
        if entry["status"] not in ALLOWED:
            raise ValueError(f"invalid status for {entry['id']}")
        for field in ("topic", "finding", "basis", "claim_boundary", "next_action"):
            if not isinstance(entry[field], str) or not entry[field].strip():
                raise ValueError(f"{field} must be non-empty for {entry['id']}")
        if entry["status"] == "CLOSED" and entry["next_action"].lower() not in {"none", "none required"}:
            raise ValueError(f"closed entry {entry['id']} must state no next action")
        if entry["status"] != "CLOSED" and entry["next_action"].lower() in {"none", "none required"}:
            raise ValueError(f"open entry {entry['id']} requires a next action")
        counts[entry["status"]] += 1
    return {"valid": True, "entry_count": len(entries), "status_counts": counts,
            "overall_status": "OPEN" if counts["OPEN"] or counts["NOT_RESOLVABLE"] else "CLOSED",
            "policy": "NO_UNSUPPORTED_CLOSURE_OR_SCIENTIFIC_CLAIMS"}
