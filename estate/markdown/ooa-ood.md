# ECXI-AI UI — OOA / OOD

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC · draft_only=true · GET only

The ECXI-AI user interfaces are a set of read-only consoles over one host contract. This page is
the object model (OOA) and the design (OOD) of that surface set. It is the reference the GWT
modules, the python host and the registry contract are all written against.

## 1. Analysis — the objects

| Object | Identity | Attributes | Behaviour | Owner of truth |
|---|---|---|---|---|
| Surface | `id` (`ECXI-AI-UI/<module>`) | route, state, hitl, owner | serve, refuse, retire | this repo + registry contract |
| Capability | `CAP-*` | name, route, module, state_ceiling | report presence, never invent | `estate/config/ui-snapshot.json` |
| Wave | `ECXI-AI-<TAG>-<date>` | repo, date, state, note | record what landed | productization waves (ECXI-AI) |
| Seat | persona id | persona, role, state | display only | estate registry roster |
| Gate | `GATE-*` | kind, policy, answer | refuse, or hand to HITL | owning service |
| Array | `GO-ECXI-AI` | version, dim, digest, lanes | hash a corpus, never execute | `arrays/GO-ECXI-AI-v3.json` |

Rules that fall straight out of the analysis:

1. A surface is never the source of a claim. It renders what a probe or a file says, with the
   timestamp of that reading.
2. State is a closed set: `LIVE`, `DRAFT`, `DARK`, `RETIRED`. Anything the host cannot verify is
   `DRAFT` or `DARK`; there is no optimistic `LIVE`.
3. Every console is GET-only. The only control that looks like a mutation asks the host for a
   scaffold draft, and the host answers `403 hitl-required`.
4. Both the console (JS on) and the rendered site (JS off) read the same contract JSON, so the
   two views cannot disagree.

## 2. Design — the module map

```
user/ecxi-ui-core/         GWT library: EcxiTokens · EcxiGet · EcxiShell · EcxiTable
user/ecxi-ai-console/      GWT entry EcxiAiConsoleEntry → /api/v1/ecxi-ai/surface
user/ecxi-iaas-console/    GWT entry IaasConsoleEntry   → /api/v1/iaas/status, /scaffold
user/ecxi-g2i/             GWT entry G2iEntry           → OE G2I routes (separate plane)
estate/python/ai/ecxi/gwui snapshot (contract) · server (host) · render (site) · cli
estate/markdown            this documentation set, rendered to estate/site
estate/solidity            EcxiUiRegistry — on-chain index of surfaces
estate/bash                build-gwt · serve-ui · render-site · deploy-static · verify
```

### Transport

`EcxiGet.json(url, handler)` is the only network call in a console. It issues `RequestBuilder.GET`
with `accept: application/json`, an 8 s timeout, and exactly one of `onJson` / `onError`. There is
deliberately no `post`, `put` or `delete` in the library — a console that needs a mutation is
mis-scoped, and the fix is a HITL action in the owning service, not a browser verb.

### Rendering

* `EcxiShell` owns the chassis: brand header with the EX mark, KPI strip, section titles, status
  line, attribution footer.
* `EcxiTable` owns tabular records: uppercase header, one row per record, last column rendered as
  a state chip (`LIVE` green, `DRAFT`/`HITL` amber, `DARK`/`REFUSED` red).
* `render.py` owns prose: markdown in, HTML5 out, same tokens, `generated` stamp in the footer.

### Tokens of record

| Token | Value | Use |
|---|---|---|
| accent | `#3300D9` | marks, badges, footer attribution |
| background | `#0b0b12` | page ground |
| card | `#12121c` | panels, KPI cells |
| line | `#242434` | hairlines, table rules |
| text | `#e8e8f0` | body |
| muted | `#8b8ba3` | labels, meta |
| ok / warn / bad | `#22c55e` / `#f59e0b` / `#dc2626` | state chips |

Accessibility obligations honoured: `:focus-visible` rings on every control, skip links on every
page, `prefers-reduced-motion` gate, AA contrast on the dark ground.

## 3. Sequence — console boot

1. Browser loads `/console/ecxi-ai/` → the war host page (`EcxiAiConsole.html`).
2. `ecxiai/ecxiai.nocache.js` loads. If the bundle is not compiled on this seat, the host answers
   with a **shim**: an amber "compiled GWT bundle absent" panel that renders the raw contract and
   links to `/site/surfaces.html`. The shim is honest, not a fake console.
3. The console issues `GET /api/v1/ecxi-ai/surface`. The host builds the payload from
   `estate/config/ui-snapshot.json`, overlaid with the GO array and productization waves when an
   ECXI-AI tree is present (`ECXI_AI_ROOT`, or the two known working-tree paths).
4. Console fills KPIs, then the capability, wave and seat tables. `mode` says `snapshot` or
   `live-import`; the footer states `draft_only`.
5. On error the console prints `UNREACHABLE` and renders no claims. Empty is better than wrong.

## 4. What is deliberately absent

Billing console, OCI live plane and EXO console are listed as `STUB` capabilities with no route.
They appear in the surface board because hiding them would misrepresent the product; they cannot
be opened because no facade exists. That is the honest shape until the owning services land.
