"""The thin profile: a Hermes seat that answers, hands off and never hosts a surface.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

A "thin" seat is the opposite of a gateway: it is reached by `hermes chat -q`, it holds no bot,
no web surface, no scheduler of its own, and it writes only into a floor. That is deliberate —
the ECXI-AI surfaces and the OE console live elsewhere, and a thin seat is how work lands on
LILSIS-C without multiplying control planes.

validate() is the whole point: it turns the definition into findings a caller can refuse on.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ATTRIBUTION = "POWERED BY ECXI \u00b7 MANAGED BY ENERGY CAPITAL LLC"

ESTATE = Path(__file__).resolve().parents[4]
CONFIG = ESTATE / "config" / "thin-agent.json"

#: The profile of record. Kept as data so a seat can diff its own config against it.
PROFILE_OF_RECORD: dict[str, Any] = {
    "name": "ECXI-THIN-01",
    "role": "thin-agent",
    "dispatch": "hermes chat -q",          # no long-lived gateway, no bot endpoints
    "surfaces": {
        "gateway": False,
        "bot": False,
        "web_ui": False,
        "scheduler": False,                # schedules live on the host profile, not the thin seat
    },
    "model": {"provider": "novita", "id": "zai-org/glm-5.3-flash", "reasoning": "low"},
    "toolsets_allow": ["terminal", "file", "session_search", "skills"],
    "toolsets_deny": ["browser", "computer_use", "cronjob_manage", "delegate_task",
                      "kanban_*", "manage_connections"],
    "lanes": {"mode": "get-only", "mutation": "refuse 403 hitl-required"},
    "floors": {
        "local": "/home/webb/{date}/{pid}",
        "nas": "~/webb/{date}/{pid}",
        "manifest": "MANIFEST.md5",
        "tag": ".TAG-{tag}-{date}",
        "registers": ["/root/.hermes/registries", "/opt/ecxi/estate-sync/registries"],
    },
    "coupling": {
        "ecxi_ai_lanes": ["KALI", "PENTAGI", "MALTEGO", "ESTATE", "SKILLS", "MODELS", "RAG",
                          "GATES", "OPS", "APPROVALS", "AUDIT", "OBSERVE", "ALERTS",
                          "DASHBOARD", "REVERSED", "THIN", "INCIDENTS", "INTEROP", "OE", "KEYS", "SCHED", "DELIVERY"],
        "oe_register": "/opt/ecxi/estate-sync/registries/ECXI-UI-WIRING-ECXI-AI-KALI-20261228.json",
        "handoff_schema": "ecxi.thin.handoff.v1",
    },
    "secrets": {"in_prompts": False, "in_receipts": False, "sha16_only": True},
    "attribution": ATTRIBUTION,
}


def load_profile(path: str | Path | None = None) -> dict[str, Any]:
    """Load the profile record: a file if present, else the record in this module."""
    if path is not None:
        p = Path(path)
        if not p.is_file():
            return dict(PROFILE_OF_RECORD)
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return dict(PROFILE_OF_RECORD)
        return data if isinstance(data, dict) else dict(PROFILE_OF_RECORD)
    return dict(PROFILE_OF_RECORD)


def validate(profile: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return {ok, violations, checks} for a profile record.

    Every violation names the field and why it matters, so a provisioning script can print it
    instead of guessing which part of a config made a seat "not thin".
    """
    p = dict(profile or load_profile())
    v: list[dict[str, str]] = []

    def bad(field: str, why: str) -> None:
        v.append({"field": field, "why": why})

    if p.get("dispatch") != "hermes chat -q":
        bad("dispatch", "a thin seat is reached by `hermes chat -q`; a gateway is a control plane")
    s = p.get("surfaces") or {}
    for key in ("gateway", "bot", "web_ui", "scheduler"):
        if s.get(key) is not False:
            bad(f"surfaces.{key}", "a thin seat hosts no surface of its own")
    model = p.get("model") or {}
    if not model.get("provider") or not model.get("id"):
        bad("model", "provider and id must be pinned or spend/behaviour drifts per call")
    allow = set(p.get("toolsets_allow") or [])
    deny = set(p.get("toolsets_deny") or [])
    overlap = allow & deny
    if overlap:
        bad("toolsets", f"allowlist and denylist overlap on {sorted(overlap)}")
    for must in ("cronjob_manage", "delegate_task"):
        if must not in deny:
            bad("toolsets_deny", f"{must} must be denied: a thin seat does not fan out or schedule")
    lanes = p.get("lanes") or {}
    if lanes.get("mode") != "get-only":
        bad("lanes.mode", "lanes are GET-only; mutations stay in the owning service")
    if "403" not in str(lanes.get("mutation", "")):
        bad("lanes.mutation", "the mutation answer must be a documented 403 hitl-required")
    floors = p.get("floors") or {}
    for key in ("local", "nas", "manifest", "tag"):
        if not floors.get(key):
            bad(f"floors.{key}", "a thin seat writes only into a floor, so the floor must be described")
    if not floors.get("registers"):
        bad("floors.registers", "registers are the SoR plane; both planes must be named")
    sec = p.get("secrets") or {}
    if sec.get("in_prompts") is not False or sec.get("in_receipts") is not False:
        bad("secrets", "secrets never enter prompts or receipts; sha16 only")
    if not p.get("attribution"):
        bad("attribution", "every surface carries the estate attribution line")

    checks = [
        {"check": "dispatch is chat -q", "ok": p.get("dispatch") == "hermes chat -q"},
        {"check": "no surfaces", "ok": all((p.get("surfaces") or {}).get(k) is False
                                           for k in ("gateway", "bot", "web_ui", "scheduler"))},
        {"check": "model pinned", "ok": bool((p.get("model") or {}).get("id"))},
        {"check": "lanes GET-only", "ok": (p.get("lanes") or {}).get("mode") == "get-only"},
        {"check": "floor described", "ok": bool((p.get("floors") or {}).get("manifest"))},
        {"check": "no secret in prompts", "ok": (p.get("secrets") or {}).get("in_prompts") is False},
    ]
    return {"ok": not v, "violations": v, "checks": checks, "profile": p.get("name"),
            "attribution": ATTRIBUTION}
