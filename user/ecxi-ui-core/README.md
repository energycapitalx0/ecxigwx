# ecxi-ui-core — shared GWT chassis

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Library module (`ai.ecxi.ui`) inherited by every ECXI console in this repo. No entry point; it
ships the brand tokens, the GET-only transport and the table/shell builders so a console contains
only its own data binding.

| Class | Role |
|---|---|
| `EcxiTokens` | brand tokens of record (accent `#3300D9`, dark ground, state colors), attribution |
| `EcxiGet` | the only network call: `RequestBuilder.GET` + strict JSON parse, 8 s timeout |
| `EcxiShell` | header with EX mark, KPI strip, section titles, status line, footer |
| `EcxiTable` | uppercase header, one row per record, last column as a state chip |

Inherit in a module descriptor:

```xml
<inherits name="ai.ecxi.ui.EcxiUi"/>
```

Rules:

* Never add a mutating verb to `EcxiGet` — a console that needs a mutation is mis-scoped.
* Never fork token values inside a console; extend `EcxiTokens`.
* Escape every dynamic string through `EcxiShell.esc`.
