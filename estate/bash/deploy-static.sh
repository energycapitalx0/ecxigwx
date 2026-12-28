#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# deploy-static.sh — stage the rendered site to a plane directory and print an md5 receipt.
#
# Usage: deploy-static.sh <target-dir>
# The target is any static root the owner Caddy already serves (e.g. an apex portal-ui dir).
# This script never edits a Caddyfile: route changes are HITL with the edge owner.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TARGET="${1:-}"
[[ -n "$TARGET" ]] || { echo "usage: $0 <target-dir>  (refusing to guess a plane)"; exit 2; }

export PYTHONPATH="$ROOT/estate/python${PYTHONPATH:+:$PYTHONPATH}"
python3 -m ai.ecxi.gwui render >/dev/null

mkdir -p "$TARGET"
# copy without deleting foreign files; the surfaces page is the deployment marker
cp -a "$ROOT/estate/site/." "$TARGET"/

echo "deployed to: $TARGET"
echo "receipt:"
( cd "$TARGET" && find . -maxdepth 2 -type f -name '*.html' -print0 | sort -z | xargs -0 md5sum ) | sed 's|^|  |'

MARK="$(grep -c 'Server-rendered view of the same contract' "$TARGET/surfaces.html" || true)"
[[ "$MARK" -ge 1 ]] && echo "MARKER OK  surfaces.html carries the server-rendered marker" || {
  echo "MARKER MISSING — wrong target or stale copy"; exit 1; }
echo "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC"
