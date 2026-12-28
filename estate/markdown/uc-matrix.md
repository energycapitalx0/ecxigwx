# ECXI-AI UI — use-case matrix

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC · UC-AIUI-01..12

Each use case names the actor, the precondition, the observable result and the state the surface
must be in. A UC marked DRAFT is authored and exercised by the test lane but not owner-approved
for a public route.

| UC | Use case | Actor | Precondition | Expected result | State |
|---|---|---|---|---|---|
| UC-AIUI-01 | Open the ECXI-AI console | Licensed operator | Host running on loopback | Console page returns HTML5, module `ecxiai` loads or shim renders | LIVE (loopback) |
| UC-AIUI-02 | Read the array of record | Operator | GO array present or snapshot vendored | KPI shows `GO-ECXI-AI vN` + docs count; `mode` names the source | LIVE |
| UC-AIUI-03 | Read capabilities | Operator | `/api/v1/ecxi-ai/surface` 200 | Capability table lists id, route, state chip; absent modules show DRAFT, never LIVE | LIVE |
| UC-AIUI-04 | Read productization waves | Operator | ECXI-AI tree present | Waves table lists `PRODUCTIZATION-*` lanes with date and state | LIVE |
| UC-AIUI-05 | Read seats | Operator | Snapshot vendored | Seat table lists personas; every seat DRAFT — no seat is claimed as live without a registry row | DRAFT |
| UC-AIUI-06 | Open the IaaS console | Operator | Host running | Parity board renders; PHI tokenize shows REFUSED | LIVE (loopback) |
| UC-AIUI-07 | Inspect parity honestly | Operator | ECXI-AI tree absent | Every unverifiable dimension shows DARK, not LIVE | LIVE |
| UC-AIUI-08 | Request a scaffold | Operator | Console loaded | GET `/api/v1/iaas/scaffold` answers `403 hitl-required`; UI prints "execute stays HITL" | LIVE |
| UC-AIUI-09 | Attempt a mutation over POST | Any client | Host running | Host answers `403` on scaffold paths, `405 GET-only-host` elsewhere; nothing mutates | LIVE |
| UC-AIUI-10 | Read the site with JavaScript off | Auditor | `render` run | `/site/surfaces.html` shows the same contract as the console, with generated stamp | LIVE |
| UC-AIUI-11 | Verify a surface on-chain | Chain owner | Registry deployed (HITL) | `isServing(id)` false unless state LIVE and hitl false; register/setState refuse non-registrar | DRAFT |
| UC-AIUI-12 | Stage the site to a plane | Edge owner | Target dir named | `deploy-static.sh` copies and prints md5 receipt; marker check proves the copy landed | DRAFT |

## Guards exercised by the test lane

* No console source contains `POST`, `PUT` or `DELETE` request construction.
* No source carries a secret-shaped literal (key prefixes, private-key banner).
* Every war page references its module's `.nocache.js` and the attribution line.
* Every markdown page renders, and the site index links every surface.
* The registry contract has no `selfdestruct`, no `delegatecall`, no `payable` entry point.

## Refusals (by design, not defects)

| Refusal | Reason |
|---|---|
| scaffold execute | HITL in the owning service; console may draft, never commit |
| PHI tokenize | Facade refuses it by contract; the console renders REFUSED |
| billing / OCI / EXO controls | No facade exists; rendered STUB with no route |
| public Caddy route | Owner edit + validate + reload, three-way md5; never scripted from this repo |
| contract deploy | Chain id, owner key and gas are HITL |
