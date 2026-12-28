"""LILSIS-C floor convention, enforced rather than described.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

A floor is where a task's artifacts live:

    /home/webb/<YYYYMMDD>/<PID>/          local floor (this seat)
    ~/webb/<YYYYMMDD>/<PID>/              NASX mirror (b_468126@5.45.64.48)
    MANIFEST.md5                          every file except itself
    .TAG-<TAG>-<YYYYMMDD>                 one line: TAG <id> <iso> md5=<manifest md5> ...

The rules this module enforces:
  * a floor without a MANIFEST is not a floor — it is a directory;
  * a tag is written AFTER the manifest, then the manifest is rebuilt so the tag is covered
    (writing the tag first is how a bundle ends up failing its own manifest line);
  * parity is measured (md5 per file), and a missing remote is reported as MISSING, never OK.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ATTRIBUTION = "POWERED BY ECXI \u00b7 MANAGED BY ENERGY CAPITAL LLC"
LOCAL_ROOT = Path("/home/webb")
NAS_HOST = "nasx"
NAS_ROOT = "~/webb"


def _md5(p: Path) -> str:
    h = hashlib.md5()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _now_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d")


@dataclass
class Floor:
    pid: str
    date: str = field(default_factory=_now_date)
    local_root: Path = LOCAL_ROOT

    @property
    def local(self) -> Path:
        return self.local_root / self.date / self.pid

    @property
    def nas(self) -> str:
        return f"{NAS_ROOT}/{self.date}/{self.pid}"

    @property
    def manifest(self) -> Path:
        return self.local / "MANIFEST.md5"

    def tags(self) -> list[Path]:
        return sorted(self.local.glob(".TAG*")) if self.local.is_dir() else []


def resolve_floor(pid: str, date: str | None = None, create: bool = False,
                  root: str | Path | None = None) -> Floor:
    f = Floor(pid=pid, date=date or _now_date(),
              local_root=Path(root) if root else LOCAL_ROOT)
    if create:
        f.local.mkdir(parents=True, exist_ok=True)
    return f


def write_manifest(f: Floor, force: bool = False) -> dict[str, Any]:
    """Build MANIFEST.md5 over every file but itself. Returns {entries, md5}.

    Refuses to overwrite an existing manifest unless `force`: a floor that already has one
    belongs to a delivered task, and silently re-manifesting it is how a delivery stops matching
    what its receipt said (measured the hard way on /home/webb/20261228/84428).
    """
    if not f.local.is_dir():
        return {"ok": False, "why": "floor missing"}
    if f.manifest.is_file() and not force:
        return {"ok": False, "why": "floor already carries MANIFEST.md5 — pass force=True",
                "md5": _md5(f.manifest),
                "entries": len([ln for ln in f.manifest.read_text(errors='replace').splitlines() if ln.strip()])}
    rows = []
    for p in sorted(f.local.rglob("*")):
        if p.is_file() and p.name != "MANIFEST.md5":
            rows.append(f"{_md5(p)}  {p.relative_to(f.local)}")
    f.manifest.write_text("\n".join(rows) + ("\n" if rows else ""))
    return {"ok": True, "entries": len(rows), "md5": _md5(f.manifest)}


def write_tag(f: Floor, tag: str, extra: dict[str, str] | None = None,
              force: bool = False) -> dict[str, Any]:
    """Tag after manifest, then re-manifest so the tag itself is covered."""
    if not f.manifest.is_file():
        return {"ok": False, "why": "manifest missing — build it first"}
    p = f.local / f".TAG-{tag}-{f.date}"
    if p.exists() and not force:
        return {"ok": False, "why": f"tag {p.name} already exists — pass force=True to replace"}
    line = [f"TAG {tag}", datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")]
    line.append(f"md5={_md5(f.manifest)}")
    for k, val in (extra or {}).items():
        line.append(f"{k}={val}")
    p.write_text(" ".join(line) + "\n")
    after = write_manifest(f, force=True)
    return {"ok": True, "tag_file": str(p), "line": p.read_text().strip(),
            "manifest_entries": after.get("entries"), "manifest_md5": after.get("md5")}


def verify_floor(f: Floor, nas: bool = True, timeout: int = 25) -> dict[str, Any]:
    """Verify the local manifest, then NAS parity when the host answers."""
    out: dict[str, Any] = {"floor": str(f.local), "checks": []}
    if not f.local.is_dir():
        out["ok"] = False
        out["checks"].append({"check": "floor exists", "ok": False})
        return out
    out["checks"].append({"check": "floor exists", "ok": True})
    if not f.manifest.is_file():
        out["ok"] = False
        out["checks"].append({"check": "manifest present", "ok": False})
        return out
    rows = [ln for ln in f.manifest.read_text(errors="replace").splitlines() if ln.strip()]
    ok = bad = 0
    for ln in rows:
        want, _, rel = ln.partition("  ")
        p = f.local / rel.strip()
        if p.is_file() and _md5(p) == want:
            ok += 1
        else:
            bad += 1
    out["checks"].append({"check": "local md5", "ok": bad == 0, "ok_n": ok, "bad_n": bad})
    out["manifest_md5"] = _md5(f.manifest)
    out["tags"] = [t.name for t in f.tags()]

    if nas:
        cmd = ["ssh", "-F", "/root/.hermes/ssh/config", "-o", "BatchMode=yes",
               "-o", "IdentitiesOnly=yes", "-o", "ConnectTimeout=8", NAS_HOST,
               f"cd {f.nas} 2>/dev/null && md5sum -c MANIFEST.md5 2>&1 | tail -200"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            text = (r.stdout or "") + (r.stderr or "")
            okn = text.count(": OK")
            badn = len([ln for ln in text.splitlines() if ln.strip() and ": OK" not in ln])
            reachable = r.returncode == 0 and okn > 0
            out["checks"].append({"check": "nas parity", "ok": reachable and badn == 0,
                                  "ok_n": okn, "bad_n": badn,
                                  "state": "REACHABLE" if reachable else "MISSING"})
        except Exception as exc:  # noqa: BLE001
            out["checks"].append({"check": "nas parity", "ok": False,
                                  "state": f"UNREACHABLE ({type(exc).__name__})"})
    out["ok"] = all(c.get("ok") for c in out["checks"])
    out["attribution"] = ATTRIBUTION
    return out


def push_manifest(f: Floor, timeout: int = 25) -> dict[str, Any]:
    """Copy MANIFEST.md5 + tag sidecars to the NAS floor (the files are already there)."""
    if not f.local.is_dir():
        return {"ok": False, "why": "floor missing"}
    files = ["MANIFEST.md5"] + [t.name for t in f.tags()]
    payload = [f"mkdir -p {f.nas}"]
    for name in files:
        payload.append(f'cat > {f.nas}/{name}')
    out = []
    for name in files:
        src = f.local / name
        if not src.is_file():
            continue
        r = subprocess.run(
            ["ssh", "-F", "/root/.hermes/ssh/config", "-o", "BatchMode=yes",
             "-o", "IdentitiesOnly=yes", "-o", "ConnectTimeout=8", NAS_HOST,
             f"cat > {f.nas}/{name}"],
            input=src.read_bytes(), capture_output=True, timeout=timeout)
        out.append({"file": name, "rc": r.returncode})
    return {"ok": all(x["rc"] == 0 for x in out), "files": out}


def as_json(f: Floor) -> str:
    return json.dumps({"local": str(f.local), "nas": f.nas, "date": f.date, "pid": f.pid},
                      indent=1)
