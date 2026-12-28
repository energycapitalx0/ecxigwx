"""ECXI GWUI — ECXI-AI user-interface host (GWT consoles + server-rendered surfaces).

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Layout of record:
  repo/user/ecxi-ui-core        shared GWT chassis (tokens, GET-only transport, table)
  repo/user/ecxi-ai-console     ECXI-AI estate console (GWT)
  repo/user/ecxi-iaas-console   IaaS deep console (GWT, HITL-gated)
  repo/user/ecxi-g2i            G2I migration console (GWT)
  repo/estate/python/ai/ecxi/gwui   this package: snapshot + host server + renderer + cli
  repo/estate/markdown          surfaces authored in markdown (rendered to HTML5)
  repo/estate/solidity          UI registry contract of record
  repo/estate/bash              build / serve / deploy / verify lanes
"""

from __future__ import annotations

__version__ = "2026.12.28-gwui-ecxi-ai"
ATTRIBUTION = "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC"

__all__ = ["__version__", "ATTRIBUTION"]
