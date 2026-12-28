"""`python3 -m ai.ecxi.thin <command>` — profile check, floor manifest/verify, handoff."""

from __future__ import annotations

import argparse
import json
import sys

from . import floor as fl
from . import profile as prof
from .handoff import handoff, write_handoff


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ai.ecxi.thin")
    ap.add_argument("command", choices=("profile", "floor", "handoff"))
    ap.add_argument("--pid", default=None)
    ap.add_argument("--date", default=None)
    ap.add_argument("--root", default=None)
    ap.add_argument("--tag", default=None)
    ap.add_argument("--task", default=None)
    ap.add_argument("--nas", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)

    if a.command == "profile":
        print(json.dumps(prof.validate(), indent=2))
        return 0 if prof.validate()["ok"] else 1

    if a.command == "floor":
        if not a.pid:
            ap.error("--pid is required for floor")
        f = fl.resolve_floor(a.pid, a.date, create=a.tag is not None, root=a.root)
        out = {"floor": fl.as_json(f)}
        if a.tag:
            out["manifest"] = fl.write_manifest(f, force=a.force)
            out["tag"] = fl.write_tag(f, a.tag, force=True)  # --tag is an explicit ask
        out["verify"] = fl.verify_floor(f, nas=a.nas)
        print(json.dumps(out, indent=2))
        return 0 if out["verify"].get("ok") else 1

    if not (a.pid and a.task):
        ap.error("--pid and --task are required for handoff")
    f = fl.resolve_floor(a.pid, a.date, root=a.root)
    doc = handoff(a.task, a.pid, str(f.local), f.nas,
                  checks=[{"check": "floor exists", "ok": f.local.is_dir()}])
    p = write_handoff(doc, f.local / "HANDOFF.json")
    print(json.dumps({"handoff": str(p), "verified": doc["verified"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
