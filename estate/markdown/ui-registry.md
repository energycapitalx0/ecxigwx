# ECXI-AI UI — registry contract

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC · `estate/solidity/EcxiUiRegistry.sol`

The consoles are off-chain and read-only. This contract is the tamper-evident **index** of which
surfaces exist, who owns them, and what state each one is in. It holds no funds, has no proxy, no
`delegatecall`, no `payable` entry point and no `selfdestruct`.

## Model

```
enum State { DRAFT, LIVE, DARK, RETIRED }

struct Surface {
    string  id;        // "ECXI-AI-UI/ecxi-ai-console"
    string  route;     // "/console/ecxi-ai/"
    address owner;     // accountable surface owner
    State   state;     // closed set above
    bool    hitl;      // a gate is pending, so the surface must not serve
    uint64  updated;   // block timestamp of the last change
}
```

## API

| Function | Access | Behaviour | Refusal |
|---|---|---|---|
| `register(id, route, owner)` | registrar | appends a surface in state DRAFT, hitl true | `EmptyField`, `AlreadyRegistered` |
| `setState(id, state, hitl)` | registrar | moves state, records the gate flag | `UnknownSurface`, `LiveRequiresRoute` |
| `setOwner(id, owner)` | registrar | reassigns accountability | `UnknownSurface` |
| `surface(id)` | view | full struct | `UnknownSurface` |
| `count()` / `keyAt(i)` | view | enumeration | — |
| `isServing(id)` | view | true only when LIVE **and** no pending HITL | — |

Constants carried on-chain so a reader never needs this page to interpret the record:
`DOMAIN = "ECXI-AI-UI"`, `VERSION = "2026.12.28-gwui-ecxi-ai"`, `DRAFT_ONLY = true`, and the
attribution string.

## Why the flag pair exists

`state` and `hitl` are separate on purpose. A surface can be built and reviewed (`DRAFT`), then
technically ready (`LIVE`) while an owner gate is still open — in that case `hitl` stays true and
`isServing` answers false. Collapsing the two into one field is how a console ends up claiming a
service nobody approved. The off-chain board mirrors this exactly: it shows the state chip and the
`draft_only`/mode footer; it never upgrades a claim because a module file exists.

## Off-chain mirror

`estate/config/ui-snapshot.json` is the readable mirror: capabilities, waves, seats, open items.
`snapshot.py` overlays it with the GO array and productization waves when an ECXI-AI tree is
present, and marks a capability LIVE only when its owning module exists in the tree. The rendered
`/site/surfaces.html` and the GWT console read the same payload.

## Deploy (HITL)

Deployment needs a chain id, an owner key and gas policy — none of which belong in a repo. The
contract ships as source with the test lane asserting its shape (single registrar, no upgrade
hatch, no value transfer). When the owner deploys, the registrar address and the deployment block
become the of-record pair, and `setState` receipts are the audit trail for every surface change.

## Test lane coverage

* `register` refuses an empty id and a duplicate id.
* `setState` refuses `LIVE` without a route, and refuses unknown ids.
* `isServing` is false for DRAFT, DARK and RETIRED regardless of `hitl`.
* Only the registrar may mutate; every other caller reverts `NotRegistrar`.
