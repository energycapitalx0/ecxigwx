# ecxi-ai-console — ECXI-AI estate console (GWT)

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

GWT module `ai.ecxi.aicons.EcxiAiConsole` (rename-to `ecxiai`, entry `EcxiAiConsoleEntry`).

## What it shows

| Block | Source | Honesty rule |
|---|---|---|
| Array KPI | `go.array` / `go.version` / `go.docs` | shows `mode`: `snapshot` or `live-import` |
| Lanes KPI | `go.lanes` count | no lane is claimed live |
| Capabilities | `capabilities[]` | a capability is LIVE only when its module exists in the tree |
| Waves | `waves[]` | `PRODUCTIZATION-*` lanes read from the ECXI-AI tree when present |
| Seats | `seats[]` | display-only; all DRAFT until a registry row says otherwise |
| Footer | — | `draft_only`, `GET only`, attribution |

## Transport

Exactly one call: `EcxiGet.json("/api/v1/ecxi-ai/surface", …)`. No token is embedded; the module
never posts. On transport or parse error the console prints `UNREACHABLE` and renders no claims.

## Build and serve

```
estate/bash/build-gwt.sh            # needs JDK + ../tools; SKIPPED otherwise
estate/bash/serve-ui.sh             # serves war/ at /console/ecxi-ai/
```

Until the bundle is compiled, the host answers `ecxiai/ecxiai.nocache.js` with a shim that states
the gap and renders the raw contract — the console never fakes a live view.
