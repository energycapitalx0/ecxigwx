"""CLI for the ECXI-AI UI host: snapshot · render · serve · selftest.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
"""

from __future__ import annotations

import argparse
import json
import sys

from . import ATTRIBUTION, __version__
from . import render as rnd
from . import reversed as rev
from . import snapshot as snap


def cmd_snapshot(args: argparse.Namespace) -> int:
    if args.which == "surface":
        data = snap.surface()
    elif args.which == "reversed":
        data = rev.case()
    else:
        data = snap.iaas_status()
    print(json.dumps(data, indent=2, default=str))
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    print(json.dumps(rnd.build_all(), indent=2))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from .server import serve

    serve(args.host, args.port)
    return 0


def cmd_selftest(args: argparse.Namespace) -> int:
    surface = snap.surface()
    iaas = snap.iaas_status()
    checks = [
        ("surface.surface == ECXI-AI", surface.get("surface") == "ECXI-AI"),
        ("surface.go present", bool((surface.get("go") or {}).get("array"))),
        ("capabilities non-empty", bool(surface.get("capabilities"))),
        ("iaas.phi_tokenize REFUSED", iaas.get("phi_tokenize") == "REFUSED"),
        ("iaas.parity non-empty", bool(iaas.get("parity"))),
        ("version", surface.get("version") == __version__),
        ("reversed lane DRAFT|DARK", rev.case().get("state") in ("DRAFT", "DARK")),
        ("reversed lawful_basis present", bool(rev.case().get("lawful_basis"))),
    ]
    ok = all(v for _, v in checks)
    for name, v in checks:
        print(f"{'PASS' if v else 'FAIL'}  {name}")
    print(f"\n{ATTRIBUTION}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m ai.ecxi.gwui", description="ECXI-AI UI host")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("snapshot", help="print the console contract JSON")
    s.add_argument("--which", choices=["surface", "iaas"], default="surface")
    s.set_defaults(fn=cmd_snapshot)

    sub.add_parser("render", help="render markdown + surfaces to estate/site").set_defaults(fn=cmd_render)

    sv = sub.add_parser("serve", help="serve consoles + site + GET-only API")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8770)
    sv.set_defaults(fn=cmd_serve)

    sub.add_parser("selftest", help="assert the contract without the estate").set_defaults(fn=cmd_selftest)

    args = ap.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
