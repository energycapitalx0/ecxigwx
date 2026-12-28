# ECXI-AI UI — deploy

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Five bash lanes, one python package and one GET-only host. Nothing in this page is a promise that
something is already public: routes and chain deploys stay HITL.

## Lanes

| Lane | Command | What it does | Failure mode |
|---|---|---|---|
| build | `estate/bash/build-gwt.sh [--require]` | compiles the four GWT modules if a JDK + `../tools` exist | `SKIPPED` exit 0 by default; exit 2 with `--require` |
| serve | `estate/bash/serve-ui.sh` | boots the host on `127.0.0.1:8770` (`GWUI_HOST`/`GWUI_PORT` override) | refuses to bind if the port is taken |
| render | `estate/bash/render-site.sh` | markdown → `estate/site`, server-rendered surfaces | exits non-zero if a doc fails to render |
| verify | `estate/bash/verify.sh` | tests + selftest + render + live probes on `:8771` | any probe red → exit 1 with the failing group named |
| deploy | `estate/bash/deploy-static.sh <target>` | copies the site to a plane directory and prints md5 receipt | refuses without a named target; marker check fails on a stale copy |

## Compile gate

The authoring seats carry no JDK and no GWT tools checkout, so GWT bundles are **not compiled
here**. That is a receipted gap, not a silent one: `build-gwt.sh` prints `SKIPPED` with the reason,
and the host serves an amber shim in place of a missing `*.nocache.js` that renders the raw
contract and points at `/site/surfaces.html`.

To close the gap on a build seat:

```
git clone https://github.com/gwtproject/tools.git ../tools   # sibling of this repo
estate/bash/build-gwt.sh --require
```

A green build prints `OK <module> → <module>/<module>.nocache.js` for each war.

## Host surface

| Route | Method | Answer |
|---|---|---|
| `/` | GET | 302 → `/site/index.html` |
| `/site/*` | GET | rendered pages (markdown output, surfaces, data JSON) |
| `/api/v1/ecxi-ai/surface` | GET | console contract (array, capabilities, waves, seats, open) |
| `/api/v1/iaas/status` | GET | parity board, gates, `phi_tokenize: REFUSED` |
| `/api/v1/routes` | GET | route table of record |
| `/api/v1/iaas/scaffold` | GET | `403 hitl-required` |
| `/console/ecxi-ai/` · `/console/iaas/` · `/console/g2i/` | GET | war host pages + statics or shim |
| any POST/PUT/DELETE | — | `403` on scaffold paths, else `405 GET-only-host` |

## Public exposure (HITL)

This repo does not touch the edge. When the owner wires a route, the sequence is the estate law:
edit the source Caddyfile (not the bind-mounted copy), `caddy validate`, three-way md5, reload, then
verify the **live URL content** by a marker string — never by the source file's md5. A stale page
means the wrong plane was updated.

## Verification receipt

`estate/bash/verify.sh` is the receipt lane. It asserts, with live HTTP codes:

```
GET  /api/v1/ecxi-ai/surface          → 200
GET  /site/surfaces.html              → 200
GET  /console/ecxi-ai/                → 200
GET  /console/ecxi-ai/ecxiai/ecxiai.nocache.js → 200 (shim when uncompiled)
GET  /api/v1/iaas/scaffold            → 403
POST /api/v1/iaas/scaffold            → 403
GET  /api/v1/iaas/status              → 200
surface.attribution starts with "POWERED BY ECXI"
```

Run it before every push; paste the tail into the closeout.
