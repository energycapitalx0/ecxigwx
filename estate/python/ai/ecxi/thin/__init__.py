"""Thin-agent kit: a pre-configured Hermes seat that couples to LILSIS-C floors.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Three parts, one contract:

  profile.py  — what "thin" means, as a validator over the Hermes profile record: dispatch by
                `hermes chat -q`, no gateway/bot surfaces, an explicit toolset allowlist, a
                pinned model/provider, GET-only lanes, secrets never in prompts.
  floor.py    — the LILSIS-C floor convention: /home/webb/<YYYYMMDD>/<PID>/ with MANIFEST.md5 and
                a .TAG-<TAG>-<date> sidecar, mirrored to NASX ~/webb/<date>/<PID>/; verifies md5
                parity instead of assuming it.
  handoff.py  — the JSON both ECXI-AI (HUD) and OE read to know where a task's artifacts are.

Nothing here writes outside the floor it is given; nothing here starts a service.
"""

from __future__ import annotations

from .profile import PROFILE_OF_RECORD, validate, load_profile  # noqa: F401
from .floor import (Floor, resolve_floor, verify_floor, write_manifest,  # noqa: F401
                    write_tag, push_manifest)
from .handoff import handoff, HANDOFF_SCHEMA  # noqa: F401

__all__ = [
    "PROFILE_OF_RECORD",
    "validate",
    "load_profile",
    "Floor",
    "resolve_floor",
    "verify_floor",
    "write_manifest",
    "write_tag",
    "push_manifest",
    "handoff",
    "HANDOFF_SCHEMA",
]

ATTRIBUTION = "POWERED BY ECXI \u00b7 MANAGED BY ENERGY CAPITAL LLC"
