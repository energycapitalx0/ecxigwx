# ecxi-iaas-console — ECXI IaaS deep console (GWT)

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

GWT module `ai.ecxi.iaasui.IaasConsole` (rename-to `ecxiiaas`, entry `IaasConsoleEntry`).

## What it shows

* Parity board from `GET /api/v1/iaas/status` — one row per dimension, `LIVE` only when the
  artifact is present, `DARK` otherwise.
* PHI tokenize KPI fixed at `REFUSED`: the facade refuses PHI by contract.
* One gate control, "Request scaffold (HITL)", which GETs `/api/v1/iaas/scaffold`. The host
  answers `403 hitl-required`; the console reports "execute stays HITL".
* Billing / OCI / EXO are STUB: shown, never dressed up as controls.

## Why one control

The console is the place an operator *reads* parity and *requests* a draft. It is never the place a
scaffold executes. That is why the button is a GET: the server's 403 is the feature, and the test
lane asserts it stays 403 (GET and POST both).

## Build and serve

```
estate/bash/build-gwt.sh
estate/bash/serve-ui.sh             # /console/iaas/
```
