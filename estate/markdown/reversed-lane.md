# REVERSED lane — a property teardown as a UI surface

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

The KALI pattern, applied to a public property instead of a toolchain. KALI reports **what is on
the seat** (tools present/missing, versions, one documented 403). REVERSED reports **what a
teardown measured about an external public property** (a tracker, index or dashboard): surface,
data model, corpus numbers, evidence-grade findings, dual-use gates — and the same single 403 on
the route that looks like an action.

## Routes

| route | method | behaviour |
|---|---|---|
| `/api/v1/ecxi-ai/reversed` | GET | the case payload: verdict, lawful basis, corpus, findings, gates |
| `/api/v1/ecxi-ai/reversed/cases` | GET | case registers found on the seat (or the bundled sample) |
| `/api/v1/ecxi-ai/reversed/doors` | GET | the capture contract: artifacts, register shape, refusals |
| `/api/v1/ecxi-ai/reversed/capture` | GET | **403 hitl-required** — capturing is a runbook, not a button |

## States, and why nothing here is LIVE

`DRAFT` — a case register was found and rendered; the lane never touches the property.
`DARK` — no register on disk. The lane says which paths it looked in; it does **not** render an
empty "0 findings" table, because that reads as "nothing found" when the truth is "nothing read".

A case register (`REGISTER-<case-id>.json`) carries, at minimum:

```json
{ "case_id": "...", "lawful_basis": {"class": "public-index", "active_probe": false,
  "auth_attempts": 0, "posts_to_site": 0, "victim_hosts_touched": 0},
  "verdict": "...", "corpus": {...}, "findings": ["..."],
  "dualuse": {"defensive": ["..."], "offensive_pathway": "...", "gates": ["..."]},
  "operator_identity": {"state": "UNSUPPORTED|NAMED"}, "artifacts": {...}, "not_probed": ["..."] }
```

## The four languages of this lane

| layer | file | what it does |
|---|---|---|
| python | `estate/python/ai/ecxi/gwui/reversed.py` | reads a register, normalises it, refuses to probe |
| bash | `estate/bash/capture-reversed.sh` | the passive capture: headers, robots, sitemaps, feed, one corpus GET, DNS/whois/CT/Wayback → case dir + MANIFEST + tag |
| solidity | `estate/solidity/ReversedCaseRegistry.sol` | sha256 of each register as an attestation; **no lawful door = no record**, zero digest = no ATTESTED |
| markdown | this file | the contract a reader is held to |

## Laws

1. **GET only.** The capture script has no verb flag; the host refuses POST on every path.
2. **One corpus fetch, no crawl.** Sample item pages; never walk 1,200 of them.
3. **The publisher is the subject, not a target.** No auth attempts, no origin probe behind a
   CDN, no POST to subscribe/analytics/contact.
4. **No packets to any victim** the property reports on. Selecting a victim and touching it is a
   fresh third-party intrusion, whatever the research framing.
5. **Numbers carry their capture.** A statistic without an artifact is DARK, not "approximately".
6. **Operator identity is UNSUPPORTED until publicly evidenced** — proxied origin + shielded
   registrant + no byline is *unidentified*, not *suspicious*.
7. **Publication gates travel with the data**: never republish a tracker's rating as fact about a
   named organisation; quote the linked original and attribute the rating.

## Adding a case

```bash
estate/bash/capture-reversed.sh livecyberattacks.com ECXI-OSINT-20261228-LCA
# read the artifacts, fill corpus/findings/gates in REGISTER-<case>.json
PYTHONPATH=estate/python python3 -m ai.ecxi.gwui snapshot --which reversed
estate/bash/verify.sh
```

The bundled `estate/config/reversed-case.json` is a **sample** so the lane renders on a clean
checkout; a real case comes from a capture directory.
