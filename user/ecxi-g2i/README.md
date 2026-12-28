# ecxi-g2i — ECXI G2I console (GWT)

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

The GWT client for the **Google → Infomaniak** migration plane. It is the UI toolkit of record
(`ecxigwx`, the estate's fork of GWT) applied to one module: a read-only console that renders
migration rows, destination products and cutover readiness from the OE JSON.

## What it talks to

| Route | Purpose |
|---|---|
| `GET /api/v1/g2i-cutover` | rows, status counts, destination products, HITL queue, gates |
| `GET /api/v1/g2i-ui` | view registry (hubs + Google-side + Infomaniak-side) |
| `GET /api/v1/google-to-infomaniak/migration` | the fifteen migration rows |

The console issues **GETs only**. Every mutation in this plane is HITL and gated in the OE
(`live_mutate`, `live_dns_write`, `live_cutover` all false). No token is embedded in the module,
the host page, or any request it makes.

## Build

Requires **JDK 17+** and **ant**, plus the GWT SDK built from this repo (`ant dist-dev` at the
repo root produces `build/lib/gwt-*.jar`).

```bash
cd user/ecxi-g2i
ant -Dgwt.sdk=/path/to/ecxigwx/build/lib dist
# output: war/g2i/  (g2i.nocache.js + g2i/ permutations)
```

Serve `war/` behind the OE (the host page expects the console at `/ui/g2i-console/`) or open
`war/G2i.html` from a static server that proxies `/api/v1/*` to the OE on `:8711`.

## Status — read this before assuming it runs

The module is **authored and committed**; it is **not compiled** on the seat that wrote it,
because that seat has no JDK and no ant (`java: command not found`), and building the GWT SDK
from source needs both plus the separate `gwtproject/tools` checkout. The runnable interfaces
today are the OE-rendered surfaces (`/ui/*`, `/ui/surface/*`); this console is the native-client
counterpart for a machine with the toolchain.

Do not describe this module as "built" or "shipping" until `ant dist` has produced
`war/g2i/g2i.nocache.js` somewhere and that artefact has been exercised.

## Module layout

```
user/ecxi-g2i/
  src/ai/ecxi/g2i/G2i.gwt.xml              module descriptor, one permutation
  src/ai/ecxi/g2i/client/G2iEntry.java     entry point: KPIs + migration table + footer
  war/G2i.html                             host page (ECXI tokens, #3300D9)
```

## Brand

Accent `#3300D9`, attribution `POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC` — present in the
module title, the host page and the rendered footer. Cipherbit is not a name for this surface.
