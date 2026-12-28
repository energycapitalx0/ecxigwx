"""Handoff record: the one JSON ECXI-AI (HUD lane) and OE both read.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

A handoff answers three questions without either side reading the other's code:
  * which task and floor produced this,
  * what was verified (and what was not),
  * where the registers and lanes that carry it live.

It is written into the floor, never into a register, so a handoff can be deleted with the task.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .profile import PROFILE_OF_RECORD, validate

ATTRIBUTION = "POWERED BY ECXI \u00b7 MANAGED BY ENERGY CAPITAL LLC"
HANDOFF_SCHEMA = "ecxi.thin.handoff.v1"


def handoff(task: str, pid: str, floor_local: str, floor_nas: str,
            checks: list[dict[str, Any]] | None = None,
            lanes: list[str] | None = None,
            registers: list[str] | None = None) -> dict[str, Any]:
    prof = validate(PROFILE_OF_RECORD)
    return {
        "schema": HANDOFF_SCHEMA,
        "task": task,
        "pid": pid,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agent": {"profile": PROFILE_OF_RECORD["name"], "role": "thin-agent",
                  "dispatch": PROFILE_OF_RECORD["dispatch"],
                  "profile_valid": prof["ok"],
                  "violations": prof["violations"]},
        "floor": {"local": floor_local, "nas": floor_nas,
                  "manifest": PROFILE_OF_RECORD["floors"]["manifest"]},
        "checks": checks or [],
        "verified": all(bool(c.get("ok")) for c in (checks or [])) if checks else False,
        "coupling": {
            "ecxi_ai_lanes": lanes or PROFILE_OF_RECORD["coupling"]["ecxi_ai_lanes"],
            "oe_register": PROFILE_OF_RECORD["coupling"]["oe_register"],
            "registers": registers or PROFILE_OF_RECORD["floors"]["registers"],
        },
        "attribution": ATTRIBUTION,
    }


def write_handoff(doc: dict[str, Any], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=1) + "\n")
    return p
