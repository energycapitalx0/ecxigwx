"""Reversed lane: a property teardown as a read-only UI surface.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

The KALI pattern applied to a teardown instead of a toolchain: a single lane that reports what
was measured about an external public property (a tracker, index or dashboard), what the
measurement cannot prove, and which actions are gated.

Law (inherited from the host, restated because this lane exists to model other people's
systems):

1. GET only — this module reads a case file; it never fetches, probes or writes.
2. Every number carries the capture that produced it, or it is DARK. A case with no register
   on disk renders DARK, never an empty "0 findings" table.
3. A teardown describes the PUBLISHER, never the entities it reports on: no victim host is a
   target of this lane, and the dual-use gates travel with the data.
4. No secrets in a case file; the test lane scans for key shapes.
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
CONFIG = ESTATE / "config"
BUNDLED = CONFIG / "reversed-case.json"

#: Where a live case register may live. Env wins, then the estate case dir, then the bundle.
CASE_CANDIDATES = [
    os.environ.get("ECXI_REVERSED_CASE", ""),
    "/opt/data/ECXI-OSINT-20261228-LCA/REGISTER-ECXI-OSINT-20261228-LCA.json",
]

SECRET_SHAPE = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_\-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})"
)

DOORS = ("passive-get", "registry", "ct", "archive", "whois")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None
    return data if isinstance(data, dict) else None


def case_paths() -> list[Path]:
    out: list[Path] = []
    for cand in CASE_CANDIDATES:
        if not cand:
            continue
        p = Path(cand)
        if p.is_file():
            out.append(p)
            continue
        if p.is_dir():
            out.extend(sorted(p.glob("REGISTER-*.json")))
    return out


def load(path: Path) -> dict[str, Any] | None:
    data = _read(path)
    if data is None or SECRET_SHAPE.search(path.read_text(errors="replace")):
        return None
    return data


def _draft(data: dict[str, Any], source: str) -> dict[str, Any]:
    """Normalise a register into the lane payload. Never promotes anything to LIVE."""
    corpus = data.get("corpus") or {}
    findings = data.get("findings") or []
    dual = data.get("dualuse") or {}
    lawful = data.get("lawful_basis") or {}
    return {
        "case_id": data.get("case_id"),
        "publisher": (data.get("subject") or data.get("publisher")
                      or (data.get("registration") or {}).get("domain") or "—"),
        "verdict": data.get("verdict"),
        "captured_at": data.get("ts"),
        "source": source,
        "state": "DRAFT",
        "state_reason": "read from a case register on disk; this lane never probes the property",
        "lawful_basis": {
            "class": lawful.get("class", "public-index"),
            "active_probe": bool(lawful.get("active_probe", False)),
            "auth_attempts": int(lawful.get("auth_attempts", 0) or 0),
            "posts_to_site": int(lawful.get("posts_to_site", 0) or 0),
            "victim_hosts_touched": int(lawful.get("victim_hosts_touched", 0) or 0),
        },
        "corpus": {
            "records": corpus.get("records"),
            "missing_ids_pct": corpus.get("missing_pct"),
            "levels": corpus.get("levels") or {},
            "sources_median": (corpus.get("sources_per_record") or {}).get("median"),
            "single_source_pct": (corpus.get("sources_per_record") or {}).get("single_pct"),
            "links": corpus.get("links"),
            "english_share_pct": corpus.get("english_share_pct"),
        },
        "findings": [{"n": i + 1, "text": str(f)} for i, f in enumerate(findings)],
        "gates": list(dual.get("gates") or []),
        "dualuse": {
            "defensive": list(dual.get("defensive") or []),
            "offensive_pathway": dual.get("offensive_pathway"),
        },
        "operator_identity": (data.get("operator_identity") or {}).get("state", "UNSUPPORTED"),
        "artifacts": len(data.get("artifacts") or {}),
        "not_probed": list(data.get("not_probed") or []),
    }


def cases() -> dict[str, Any]:
    found = []
    for p in case_paths():
        data = load(p)
        if data is None:
            continue
        found.append({"case_id": data.get("case_id"), "path": str(p),
                      "verdict": (data.get("verdict") or "")[:140]})
    if not found and BUNDLED.is_file():
        data = load(BUNDLED)
        if data:
            found.append({"case_id": data.get("case_id"), "path": str(BUNDLED),
                          "verdict": (data.get("verdict") or "")[:140], "bundled": True})
    return {
        "surface": "ECXI-AI",
        "lane": "REVERSED",
        "version": __version__,
        "attribution": ATTRIBUTION,
        "cases": found,
        "count": len(found),
        "draft_only": True,
        "note": "case registers on this seat; add one by landing REGISTER-*.json in the case dir",
    }


def case(case_id: str | None = None) -> dict[str, Any]:
    """The reversed-lane payload: newest matching case, else bundled sample, else DARK."""
    chosen: tuple[Path, dict[str, Any]] | None = None
    for p in case_paths():
        data = load(p)
        if data is None:
            continue
        if case_id and str(data.get("case_id")) != case_id:
            continue
        chosen = (p, data)
        break
    if chosen is None and BUNDLED.is_file():
        data = load(BUNDLED)
        if data is not None and (case_id is None or str(data.get("case_id")) == case_id):
            chosen = (BUNDLED, data)

    if chosen is None:
        return {
            "surface": "ECXI-AI", "lane": "REVERSED", "version": __version__,
            "attribution": ATTRIBUTION, "state": "DARK",
            "state_reason": ("no case register found; expected "
                             "ECXI_REVERSED_CASE, a case dir, or estate/config/reversed-case.json"),
            "case_id": case_id, "findings": [], "corpus": {}, "gates": [], "draft_only": True,
        }

    path, data = chosen
    payload = _draft(data, source_kind(str(path)))
    payload.update({"surface": "ECXI-AI", "lane": "REVERSED", "version": __version__,
                    "attribution": ATTRIBUTION, "draft_only": True,
                    "rendered_at": now()})
    return payload


def source_kind(path: str) -> str:
    if str(BUNDLED) == path:
        return "bundled-sample"
    if path.startswith("/opt/data/ECXI-OSINT-"):
        return "estate-case-dir"
    return "case-file"


def doors() -> dict[str, Any]:
    """The capture contract, so a reader can see how a case is produced without doing it."""
    return {
        "surface": "ECXI-AI", "lane": "REVERSED", "version": __version__,
        "attribution": ATTRIBUTION, "doors": list(DOORS), "draft_only": True,
        "contract": {
            "capture": "estate/bash/capture-reversed.sh <host> <case-id>",
            "artifacts": ["headers.txt", "robots.txt", "sitemap.xml", "feed.xml",
                          "api-corpus.json", "ct.json", "whois.txt", "MANIFEST.md5"],
            "register": "REGISTER-<case-id>.json with lawful_basis, corpus, findings, gates",
            "attest": "estate/solidity/ReversedCaseRegistry.sol (sha256 of the register)",
        },
        "refusals": [
            "no POST to the property (subscribe/analytics/contact) — that is a write",
            "no auth attempt, no origin probe behind the CDN",
            "no packets to any victim the property reports on",
        ],
    }


if __name__ == "__main__":  # pragma: no cover - operator convenience
    print(json.dumps(case(), indent=2, default=str))
