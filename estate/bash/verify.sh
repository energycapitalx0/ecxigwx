#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# verify.sh — the receipt lane: unit tests, contract selftest, render, then live probes
# against a throwaway loopback host (GET 200s, scaffold 403, POST 405).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export PYTHONPATH="$ROOT/estate/python${PYTHONPATH:+:$PYTHONPATH}"
PORT="${GWUI_VERIFY_PORT:-8771}"
FAILS=0
ok()   { printf 'PASS  %s\n' "$*"; }
bad()  { printf 'FAIL  %s\n' "$*"; FAILS=$((FAILS+1)); }

echo "== tests =="
python3 "$ROOT/estate/tests/test_ui_completion.py" || FAILS=$((FAILS+1))

echo
echo "== contract selftest =="
python3 -m ai.ecxi.gwui selftest || FAILS=$((FAILS+1))

echo
echo "== render =="
python3 -m ai.ecxi.gwui render >/dev/null || FAILS=$((FAILS+1))
[[ -f "$ROOT/estate/site/index.html" ]] && ok "site/index.html rendered" || bad "site/index.html missing"

echo
echo "== live probes on 127.0.0.1:$PORT =="
python3 -m ai.ecxi.gwui serve --host 127.0.0.1 --port "$PORT" >/tmp/gwui-verify.log 2>&1 &
PID=$!
cleanup() { kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; }
trap cleanup EXIT

for _ in $(seq 1 40); do
  curl -fsS -o /dev/null "http://127.0.0.1:$PORT/api/v1/routes" 2>/dev/null && break
  sleep 0.25
done

code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }

c=$(code "http://127.0.0.1:$PORT/api/v1/ecxi-ai/reversed")
[[ "$c" == "200" ]] && ok "GET /api/v1/ecxi-ai/reversed → 200" || bad "GET /api/v1/ecxi-ai/reversed → $c"

c=$(code "http://127.0.0.1:$PORT/api/v1/ecxi-ai/reversed/capture")
[[ "$c" == "403" ]] && ok "GET /api/v1/ecxi-ai/reversed/capture → 403 hitl-required" || bad "capture route → $c"

c=$(code "http://127.0.0.1:$PORT/api/v1/ecxi-ai/surface")
[[ "$c" == "200" ]] && ok "GET /api/v1/ecxi-ai/surface → $c" || bad "GET surface → $c"

c=$(code "http://127.0.0.1:$PORT/site/surfaces.html")
[[ "$c" == "200" ]] && ok "GET /site/surfaces.html → $c" || bad "GET surfaces → $c"

c=$(code "http://127.0.0.1:$PORT/console/ecxi-ai/")
[[ "$c" == "200" ]] && ok "GET /console/ecxi-ai/ → $c" || bad "GET console host page → $c"

c=$(code "http://127.0.0.1:$PORT/console/ecxi-ai/ecxiai/ecxiai.nocache.js")
[[ "$c" == "200" ]] && ok "GET missing-bundle shim → $c" || bad "GET shim → $c"

c=$(code "http://127.0.0.1:$PORT/api/v1/iaas/scaffold")
[[ "$c" == "403" ]] && ok "GET /api/v1/iaas/scaffold → $c hitl-required" || bad "GET scaffold → $c (want 403)"

c=$(code -X POST "http://127.0.0.1:$PORT/api/v1/iaas/scaffold")
[[ "$c" == "403" ]] && ok "POST scaffold → $c refused" || bad "POST scaffold → $c (want 403)"

c=$(code "http://127.0.0.1:$PORT/api/v1/iaas/status")
[[ "$c" == "200" ]] && ok "GET /api/v1/iaas/status → $c" || bad "GET iaas status → $c"

curl -s "http://127.0.0.1:$PORT/api/v1/ecxi-ai/surface" | python3 -c 'import json,sys;d=json.load(sys.stdin);assert d["attribution"].startswith("POWERED BY ECXI");print("PASS  surface attribution present")' || bad "attribution missing"

echo
if [[ "$FAILS" -eq 0 ]]; then
  echo "VERIFY GREEN · ECXI-AI UI host · POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC"
  exit 0
fi
echo "VERIFY RED · $FAILS failing group(s)"
exit 1
