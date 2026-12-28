#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# render-site.sh — markdown → HTML5 site of record (estate/site).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export PYTHONPATH="$ROOT/estate/python${PYTHONPATH:+:$PYTHONPATH}"

python3 -m ai.ecxi.gwui render
echo "site: $ROOT/estate/site"
ls -1 "$ROOT/estate/site"/*.html | sed 's|.*/|  |'
