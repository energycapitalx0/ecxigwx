#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# serve-ui.sh — boot the ECXI-AI UI host (GWT war trees + rendered site + GET-only API).
#
# Loopback by default. 0.0.0.0 is an explicit choice for estate-LAN exposures; public
# exposure is HITL through the owner Caddy, never through this script.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HOST="${GWUI_HOST:-127.0.0.1}"
PORT="${GWUI_PORT:-8770}"

export PYTHONPATH="$ROOT/estate/python${PYTHONPATH:+:$PYTHONPATH}"

echo "ECXI-AI UI host · repo $ROOT · $HOST:$PORT"
echo "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC"
exec python3 -m ai.ecxi.gwui serve --host "$HOST" --port "$PORT"
