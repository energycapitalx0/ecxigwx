# estate — ECXI-AI UI host, docs, contracts, lanes

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

This directory is the non-Java half of the ECXI-AI user interfaces in this repo. It hosts the GWT
war trees, builds the server-rendered site, answers the GET-only API, and carries the registry
contract and the verification lane.

```
estate/
  python/ai/ecxi/gwui/     snapshot.py · server.py · render.py · cli.py
  config/ui-snapshot.json  capability/wave/seat/open board consumed by the consoles
  config/routes.json       route table of record (GET only)
  markdown/                OOA/OOD, UC matrix, deploy, registry, reversed-lane — rendered to site/
  site/                    generated HTML5 (do not hand-edit)
  solidity/                EcxiUiRegistry.sol · ReversedCaseRegistry.sol
  bash/                    build-gwt · serve-ui · render-site · deploy-static · verify ·
                           capture-reversed (passive case capture)
  tests/                   test_ui_completion.py (24 checks, dependency-free)
```

## Quick start

```
estate/bash/render-site.sh                 # markdown -> estate/site
estate/bash/serve-ui.sh                    # http://127.0.0.1:8770/
estate/bash/verify.sh                      # tests + selftest + live probe receipt
PYTHONPATH=estate/python python3 -m ai.ecxi.gwui snapshot --which surface
```

## Laws

1. GET only. Mutations are HITL in the owning service; the host answers `403 hitl-required`.
2. No claim a probe cannot back. Unverifiable dimensions render DRAFT/DARK, never LIVE.
3. Prose in markdown, rendered by `render.py` — never hand-typed HTML for prose.
4. Tokens of record only: accent `#3300D9` on the dark ground `#0b0b12`.
5. No secrets in this tree; the test lane scans every authored file for key shapes.

## State

* GWT modules: authored; **not compiled** on this seat (no JDK / `../tools`). `build-gwt.sh`
  receipts the gap and the host serves an honest shim for a missing bundle.
* Registry contract: authored + shape-tested; chain deploy HITL.
* REVERSED lane: live (`/api/v1/ecxi-ai/reversed`), reads a case register or the bundled
  sample, renders DRAFT|DARK and never probes the property. Capture: `estate/bash/capture-reversed.sh`.
* Public routes: none from this repo; owner Caddy edit is HITL.
