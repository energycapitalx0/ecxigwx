"""Snapshot builder: turns estate artifacts into the JSON the consoles read.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Law: this module reads local files only. No network, no secrets, no live external calls.
Every state it cannot verify is reported as DRAFT or DARK — never as LIVE.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import ATTRIBUTION, __version__

ESTATE = Path(__file__).resolve().parents[4]
REPO = ESTATE.parent
CONFIG = ESTATE / "config"

SECRET_SHAPE = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_\-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})"
)

AI_ROOT_CANDIDATES = [
    os.environ.get("ECXI_AI_ROOT", ""),
    "/opt/data/ECXI-AI-PRODUCTIZE-20261221",
    "/opt/data/github-energycapitalx0/ECXI-AI",
]


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ai_root() -> Path | None:
    """First existing ECXI-AI working tree (artifacts only — imported, never written)."""
    for cand in AI_ROOT_CANDIDATES:
        if not cand:
            continue
        p = Path(cand)
        if (p / "arrays" / "GO-ECXI-AI-v3.json").is_file():
            return p
    return None


def _load_json(path: Path, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(fallback)


def config(name: str) -> dict[str, Any]:
    return _load_json(CONFIG / name, {})


def surface() -> dict[str, Any]:
    """The ECXI-AI surface contract consumed by EcxiAiConsoleEntry."""
    base = config("ui-snapshot.json")
    root = ai_root()
    mode = "snapshot"
    go = dict(base.get("go") or {})

    if root is not None:
        raw = _load_json(root / "arrays" / "GO-ECXI-AI-v3.json", {})
        if raw.get("array"):
            go = {
                "array": raw.get("array"),
                "version": raw.get("version"),
                "docs": raw.get("docs"),
                "digest": raw.get("digest"),
                "lanes": raw.get("lanes") or [],
            }
            mode = "live-import"

    waves = list(base.get("waves") or [])
    if root is not None:
        lanes = []
        for d in sorted(root.glob("PRODUCTIZATION-*")):
            if d.is_dir():
                lanes.append(
                    {
                        "id": d.name.replace("PRODUCTIZATION-", ""),
                        "repo": "ECXI-AI",
                        "date": datetime.fromtimestamp(d.stat().st_mtime, timezone.utc)
                        .strftime("%Y-%m-%d"),
                        "state": "LANDED",
                    }
                )
        if lanes:
            waves = lanes + waves

    caps = []
    for c in base.get("capabilities") or []:
        item = dict(c)
        # a capability is LIVE only when its owning module is present in the tree
        owner = item.get("module", "")
        present = bool(owner) and (ESTATE / owner).exists()
        if root is not None and item.get("ai_path"):
            present = present or (root / item["ai_path"]).exists()
        item["state"] = item.get("state_ceiling", "DRAFT") if not present else "LIVE"
        caps.append(item)

    out = {
        "surface": "ECXI-AI",
        "version": __version__,
        "generated": now(),
        "mode": mode,
        "draft_only": bool(base.get("draft_only", True)),
        "attribution": ATTRIBUTION,
        "go": go,
        "capabilities": caps,
        "waves": waves,
        "seats": base.get("seats") or [],
        "open": base.get("open") or [],
        "source_root": str(root) if root else None,
    }
    assert_no_secrets(out)
    return out


def iaas_status() -> dict[str, Any]:
    """Honest parity board for the IaaS console. No claim a probe cannot back."""
    root = ai_root()
    checks = [
        ("GO array", "arrays/GO-ECXI-AI-v3.json", "LIVE"),
        ("IaaS UI package", "ai/ecxi/iaas_ui/facade.py", "LIVE"),
        ("Static console", "ai/ecxi/iaas_ui/static/index.html", "LIVE"),
        ("Solidity registry", "ai/ecxi/iaas_ui/solidity/EcxiIaasUIRegistry.sol", "LIVE"),
        ("Bash lanes", "ai/ecxi/iaas_ui/bash/iaas-ui-serve.sh", "LIVE"),
    ]
    parity = []
    for name, rel, live in checks:
        found = bool(root) and (root / rel).is_file()
        parity.append(
            {
                "name": name,
                "expected": "present",
                "actual": "present" if found else "absent",
                "state": live if found else "DARK",
            }
        )

    solidity = ESTATE / "solidity" / "EcxiUiRegistry.sol"
    parity.append(
        {
            "name": "UI registry contract (this repo)",
            "expected": "present",
            "actual": "present" if solidity.is_file() else "absent",
            "state": "LIVE" if solidity.is_file() else "DARK",
        }
    )

    return {
        "status": "ok",
        "version": __version__,
        "generated": now(),
        "draft_only": True,
        "attribution": ATTRIBUTION,
        "phi_tokenize": "REFUSED",
        "gates": {
            "scaffold_execute": "403 hitl-required",
            "billing": "STUB",
            "oci": "STUB",
            "exo": "STUB",
        },
        "parity": parity,
        "source_root": str(root) if root else None,
    }


def routes() -> dict[str, Any]:
    return _load_json(CONFIG / "routes.json", {"routes": []})


def assert_no_secrets(obj: Any) -> None:
    blob = json.dumps(obj, default=str)
    m = SECRET_SHAPE.search(blob)
    if m:
        raise ValueError(f"secret-shaped literal in snapshot payload: {m.group(0)[:12]}…")
