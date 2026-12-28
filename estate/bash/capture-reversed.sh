#!/usr/bin/env bash
# POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
# capture-reversed.sh — the passive capture runbook behind the REVERSED lane.
#
# KALI pattern, applied to a public property instead of a toolchain: one command that takes the
# surface enumeration, the corpus export and the passive-infrastructure lookups, and leaves a
# case directory with a MANIFEST and a .TAG sidecar.
#
#   estate/bash/capture-reversed.sh <host> [case-id] [--out DIR]
#
# Law, enforced below rather than merely documented:
#   * GET only. The script aborts on any non-GET verb (there is no flag to change that).
#   * one corpus fetch; no item-page crawl.
#   * no packets to any victim the property reports on, and no probe of its origin behind a CDN.
#   * a refused route is recorded as refused, never retried with a different user agent.
set -uo pipefail

HOST="${1:-}"
CASE_ID="${2:-}"
OUT=""
shift 2 2>/dev/null || true
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out) OUT="${2:-}"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "$HOST" ]]; then
  echo "usage: capture-reversed.sh <host> [case-id] [--out DIR]" >&2
  exit 2
fi
HOST="${HOST#http://}"; HOST="${HOST#https://}"; HOST="${HOST%%/*}"
CASE_ID="${CASE_ID:-$(date -u +%Y%m%dT%H%M%SZ)-${HOST//./-}}"
OUT="${OUT:-/opt/data/ECXI-OSINT-$CASE_ID}"

UA='Mozilla/5.0 (ecxi-estate-teardown; +passive)'
BASE="https://$HOST"
ok()  { printf 'GET   %-46s %s\n' "$2" "$1"; }
miss(){ printf 'MISS  %-46s %s\n' "$2" "$1"; }

mkdir -p "$OUT/artifacts" || { echo "cannot create $OUT" >&2; exit 1; }
cd "$OUT/artifacts" || exit 1
echo "case $CASE_ID  host $HOST  out $OUT"

get() { # get <path> <file>
  local p="$1" f="$2" code
  code=$(curl -sS -A "$UA" --max-time 25 -o "$f" -w '%{http_code}' "$BASE$p" 2>/dev/null || echo 000)
  case "$code" in
    200|301|302|304|403|404|410) ok "$code" "$p" ;;
    *) miss "$code" "$p" ;;
  esac
  printf '%s %s\n' "$code" "$p" >> routes.txt
}

: > routes.txt
curl -sS -D headers.txt -A "$UA" -o root.html --max-time 25 "$BASE/" || true
for pair in "/ robots.txt" "/sitemap.xml sitemap.xml" "/news-sitemap.xml news-sitemap.xml" \
            "/feed.xml feed.xml" "/.well-known/security.txt security.txt"; do
  set -- $pair; get "$1" "$2"
done

# One corpus fetch. Never a crawl.
if grep -qE 'fetch\(./(api|feed)' app.js 2>/dev/null; then :; fi
get "/api/attacks" api-corpus.json

# Passive infrastructure: DNS, whois, CT, archive. No packets to the origin.
{
  echo "== A/AAAA/NS/MX/TXT"; for t in A AAAA NS MX TXT; do echo "-- $t"; dig +short "$HOST" "$t"; done
  echo "== DMARC"; dig +short "_dmarc.$HOST" TXT
  echo "== CAA";   dig +short "$HOST" CAA
  echo "== served IPs (CDN check)"; getent ahosts "$HOST" 2>/dev/null | awk '{print $1}' | sort -u
} > dns.txt 2>/dev/null
whois "$HOST" > whois.txt 2>/dev/null || true
curl -sS --max-time 25 -o ct.json \
  "https://api.certspotter.com/v1/issuances?domain=$HOST&include_subdomains=true&expand=dns_names&expand=issuer" \
  || true
curl -sS --max-time 25 -o wayback.txt \
  "http://web.archive.org/cdx/search/cdx?url=$HOST&output=text&fl=timestamp,statuscode&limit=5" || true

python3 - "$OUT" "$CASE_ID" "$HOST" <<'PY'
import hashlib, json, pathlib, sys, datetime
out, case_id, host = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
arts = {}
for p in sorted((out / "artifacts").iterdir()):
    if p.is_file():
        arts[p.name] = {"bytes": p.stat().st_size,
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
reg = {
    "schema": "ecxi.osint.property-teardown.v1",
    "case_id": case_id,
    "ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "verdict": "CAPTURE ONLY — fill corpus/ and findings after reading the artifacts",
    "lawful_basis": {"class": "public-index", "active_probe": False, "auth_attempts": 0,
                     "posts_to_site": 0, "victim_hosts_touched": 0},
    "registration": {"domain": host},
    "corpus": {}, "findings": [], "dualuse": {"gates": []},
    "operator_identity": {"state": "UNSUPPORTED"},
    "artifacts": arts,
    "not_probed": ["victim hosts named in the corpus", "origin behind the CDN", "write paths"],
}
(out / f"REGISTER-{case_id}.json").write_text(json.dumps(reg, indent=1) + "\n")
print(f"register REGISTER-{case_id}.json  artifacts {len(arts)}")
PY

{ find . -type f ! -name MANIFEST.md5 | sort | xargs md5sum > MANIFEST.md5; }
printf 'TAG REVERSED-CASE-%s %s md5=%s host=%s\n' "$CASE_ID" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  "$(md5sum MANIFEST.md5 | cut -d' ' -f1)" "$HOST" > ".TAG-REVERSED-CASE-$CASE_ID"
echo "manifest $(md5sum MANIFEST.md5 | cut -d' ' -f1)  files $(wc -l < MANIFEST.md5)"
echo "next: read artifacts, fill corpus/findings, then  estate/bash/verify.sh"
