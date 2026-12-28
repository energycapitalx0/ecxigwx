# THIN AGENT — a pre-configured Hermes seat coupled to LILSIS-C floors

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

A **thin** seat is the opposite of a gateway. It is reached by `hermes chat -q`, it hosts no bot,
no web surface and no scheduler of its own, and it writes **only into a floor**. ECXI-AI surfaces
and the OE console live elsewhere; a thin seat is how work lands on LILSIS-C without multiplying
control planes.

## The record

`estate/config/thin-agent.json` (mirrored as `ai.ecxi.thin.profile.PROFILE_OF_RECORD`):

| field | value | why |
|---|---|---|
| `dispatch` | `hermes chat -q` | a gateway is a control plane; a thin seat answers one question at a time |
| `surfaces.*` | all `false` | no gateway / bot / web_ui / scheduler on the seat |
| `model` | `novita` / `zai-org/glm-5.3-flash` (low) | spend discipline of record for the dualuse seat |
| `toolsets_allow` | terminal, file, session_search, skills | what a seat needs to do floor work |
| `toolsets_deny` | browser, computer_use, cronjob_manage, delegate_task, kanban_*, manage_connections | a thin seat does not fan out, schedule, or drive a desktop |
| `lanes` | `get-only`, mutation = `403 hitl-required` | mutations stay in the owning service |
| `floors` | `/home/webb/{date}/{pid}` → `~/webb/{date}/{pid}` | the estate's own convention |
| `secrets` | never in prompts or receipts, sha16 only | |

## Validate, don't assume

```bash
python3 -m ai.ecxi.thin profile          # 6 checks + a named violation per broken field
estate/bash/provision-thin-agent.sh --check --home ~/.hermes
```

`validate()` returns `{ok, violations[], checks[]}`. Each violation names the **field** and the
reason — `surfaces.scheduler: a thin seat hosts no surface of its own` — so a provisioning run
prints the defect instead of guessing which line made a seat "not thin".

## Provision

```bash
estate/bash/provision-thin-agent.sh --home ~/.hermes        # writes config.yaml, AGENTS.md, THIN-PROFILE.json
estate/bash/provision-thin-agent.sh --check --home ~/.hermes # verify an existing seat, writes nothing
```

It is idempotent by construction: three files, all generated from the record, then re-validated.
It never starts a service and never touches a register.

## Floors (the coupling that matters)

```bash
python3 -m ai.ecxi.thin floor --pid 84428 --tag THIN-AGENT-PROVISION --nas
python3 -m ai.ecxi.thin handoff --pid 84428 --task "what this task produced"
```

Rules the module enforces rather than documents:

1. **A floor without `MANIFEST.md5` is not a floor, it is a directory.**
2. **`write_manifest` refuses an existing manifest** unless `force=True`. A floor that already
   has one belongs to a delivered task; silently re-manifesting it is how a delivery stops
   matching its receipt. *(Learned the hard way: an early smoke test re-manifested
   `/home/webb/20261228/84428` from 289 to 296 entries and dropped a stray tag into a live
   delivery. Restored from the NAS mirror; the guard exists so it cannot recur.)*
3. **Tag order**: the tag records the **content** manifest md5, then `MANIFEST.md5` is rebuilt so
   the tag file itself is covered. The md5 inside a tag therefore predates the tag — that is not
   a bug, and "fixing" it is an infinite loop.
4. **Parity is measured per file.** A missing NAS floor reports `MISSING`, never `OK`, and a
   sandbox run (`--root /tmp/floors`) correctly reports `nas parity MISSING` because there is no
   remote counterpart.

## Handoff (what ECXI-AI and OE read)

`ai.ecxi.thin.handoff` emits `ecxi.thin.handoff.v1`:

```json
{ "schema": "ecxi.thin.handoff.v1", "task": "...", "pid": "84428",
  "agent": {"profile": "ECXI-THIN-01", "dispatch": "hermes chat -q", "profile_valid": true},
  "floor": {"local": "/home/webb/20261228/84428", "nas": "~/webb/20261228/84428", "manifest": "MANIFEST.md5"},
  "checks": [...], "verified": true,
  "coupling": {"ecxi_ai_lanes": [15 lanes], "oe_register": ".../ECXI-UI-WIRING-...json",
               "registers": ["/root/.hermes/registries", "/opt/ecxi/estate-sync/registries"]} }
```

The HUD's **THIN** lane reads this shape; the OE console reads the same registers. Neither side
parses the other's code.

## What a thin seat is *not* allowed to do

- host a surface (gateway, bot, web UI, scheduler) — that is the host profile's job;
- fan out (`delegate_task`) or schedule (`cronjob_manage`) — those belong to a seat with an owner
  watching the loop;
- mutate a lane — every lane answers `403 hitl-required` on its action route;
- write outside a floor, or into a floor that already has a manifest without `force`;
- put a secret in a prompt or a receipt.
