#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# build-gwt.sh — compile the ECXI-AI GWT console modules if this seat has a JDK + GWT tools.
#
# The authoring seats carry no JDK and no ../tools checkout, so by default this lane reports
# SKIPPED and exits 0. Pass --require to turn that into a hard failure (CI on a build seat).
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
REQUIRE=0
[[ "${1:-}" == "--require" ]] && REQUIRE=1

MODULES=(ecxi-ui-core ecxi-ai-console ecxi-iaas-console ecxi-g2i)

say() { printf '%s\n' "$*"; }
fail_or_skip() {
  say "SKIPPED: $*"
  if [[ "$REQUIRE" -eq 1 ]]; then
    say "build refused (--require): $*"
    exit 2
  fi
  exit 0
}

command -v java >/dev/null 2>&1 || fail_or_skip "no java on PATH"
command -v ant  >/dev/null 2>&1 || fail_or_skip "no ant on PATH"
GWT_TOOLS="${GWT_TOOLS:-$ROOT/../tools}"
[[ -d "$GWT_TOOLS" ]] || fail_or_skip "GWT tools repo not found at $GWT_TOOLS (set GWT_TOOLS)"

say "ECXI-AI GWT build · tools=$GWT_TOOLS"
say "modules: ${MODULES[*]}"

cd "$ROOT"
# Only the user/ modules are built; the SDK itself is not in scope for the UI lane.
ant -Dgwt.tools="$GWT_TOOLS" -f build.xml dist-dev || {
  say "ant dist-dev failed — authoring-only seats must not claim a compiled bundle"
  exit 1
}

for m in "${MODULES[@]}"; do
  war="$ROOT/user/$m/war"
  if compgen -G "$war/*/*.nocache.js" >/dev/null; then
    say "OK   $m → $(cd "$war" && ls */*.nocache.js | tr '\n' ' ')"
  else
    say "MISS $m → no compiled bundle under $war"
  fi
done

say "compiled output is served by: estate/bash/serve-ui.sh"
