"""Markdown to HTML5 renderer of record for the ECXI-AI UI surfaces.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Estate UI law: prose lives in markdown (estate/markdown) and is rendered by this python
builder — never hand-typed HTML for prose pages. Tokens are the estate brand tokens
(accent #3300D9). The renderer also emits a server-rendered surfaces page so the console
data is readable with JavaScript off or before the GWT bundle is compiled.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import markdown

from . import ATTRIBUTION, __version__
from . import snapshot as snap

ESTATE = snap.ESTATE
DOCS = ESTATE / "markdown"
SITE = ESTATE / "site"

NAV = [
    ("index.html", "Overview"),
    ("surfaces.html", "Surfaces"),
    ("uc-matrix.html", "UC matrix"),
    ("ooa-ood.html", "OOA / OOD"),
    ("deploy.html", "Deploy"),
    ("ui-registry.html", "UI registry"),
]

CSS = """
:root{--accent:#3300D9;--bg:#0b0b12;--card:#12121c;--line:#242434;--text:#e8e8f0;--muted:#8b8ba3}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
 font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{display:flex;align-items:center;gap:10px;padding:.7rem 1.2rem;background:var(--card);
 border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.mark{display:inline-block;width:26px;height:26px;line-height:26px;text-align:center;border-radius:7px;
 background:var(--accent);color:#fff;font-weight:800;font-size:11px}
nav{margin-left:auto;display:flex;gap:14px;flex-wrap:wrap}
nav a{color:var(--muted);text-decoration:none;font-size:12px}
nav a.on,nav a:hover{color:var(--text)}
main{max-width:980px;margin:0 auto;padding:1.4rem 1.2rem 3rem}
h1{font-size:24px;margin:.2rem 0 .6rem}
h2{font-size:17px;margin:1.6rem 0 .5rem;padding-top:.6rem;border-top:1px solid var(--line)}
h3{font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
a{color:#8f7bff}
code{background:#16161f;border:1px solid var(--line);border-radius:4px;padding:0 4px;font-size:12.5px}
pre{background:#101019;border:1px solid var(--line);border-radius:8px;padding:.8rem;overflow:auto}
pre code{border:0;background:none;padding:0}
table{width:100%;border-collapse:collapse;margin:.6rem 0;font-size:13px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-size:10.5px;text-transform:uppercase;letter-spacing:.06em}
.chip{border:1px solid var(--muted);color:var(--muted);border-radius:999px;padding:1px 7px;
 font-size:10px;font-weight:700;white-space:nowrap}
.draft{border-color:#f59e0b;color:#f59e0b}.live{border-color:#22c55e;color:#22c55e}
.dark{border-color:#dc2626;color:#dc2626}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin-top:1rem}
.card{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:.8rem}
.card h3{margin:.1rem 0 .3rem;color:var(--text);text-transform:none;font-size:14px;letter-spacing:0}
.card p{margin:.2rem 0;color:var(--muted);font-size:12px}
footer{max-width:980px;margin:0 auto;padding:1rem 1.2rem 2.5rem;color:var(--muted);font-size:11px;
 border-top:1px solid var(--line)}
footer b{color:var(--accent)}
.skip{position:absolute;left:-9999px}.skip:focus{left:8px;top:8px;background:var(--accent);
 color:#fff;padding:6px 10px;z-index:9}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""


def chip(state: str) -> str:
    s = (state or "—").upper()
    cls = "chip draft"
    if s in ("LIVE", "OK", "LANDED", "GREEN"):
        cls = "chip live"
    elif s in ("DARK", "DOWN", "RED", "REFUSED"):
        cls = "chip dark"
    return f'<span class="{cls}">{html.escape(state or "—")}</span>'


def page(title: str, body: str, active: str = "", badge: str = "READ-ONLY") -> str:
    links = "".join(
        f'<a href="{href}" class="{"on" if href == active else ""}">{label}</a>' for href, label in NAV
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ECXI · {html.escape(title)}</title>
<meta name="theme-color" content="#3300D9">
<meta name="generator" content="ai.ecxi.gwui.render {__version__}">
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header>
  <span class="mark">EX</span>
  <b>ECXI-AI</b><span style="color:#8b8ba3;font-size:11px">user interfaces</span>
  <span class="chip" style="margin-left:8px">{html.escape(badge)}</span>
  <nav>{links}</nav>
</header>
<main id="main">
{body}
</main>
<footer><b>{ATTRIBUTION}</b> · generated {snap.now()} · renderer ai.ecxi.gwui.render {__version__}
 · GET only · every mutation is HITL</footer>
</body>
</html>
"""


def md_to_html(text: str) -> tuple[str, str]:
    """Return (h1 title, html body) for a markdown document."""
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "attr_list"])
    body = md.convert(text)
    title = "ECXI"
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    return title, body


def render_docs() -> list[Path]:
    DOCS.mkdir(parents=True, exist_ok=True)
    SITE.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for src in sorted(DOCS.glob("*.md")):
        title, body = md_to_html(src.read_text(encoding="utf-8"))
        out = SITE / (src.stem + ".html")
        out.write_text(page(title, body, out.name), encoding="utf-8")
        written.append(out)
    return written


def _table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def render_surfaces() -> Path:
    surface = snap.surface()
    iaas = snap.iaas_status()

    go = surface.get("go") or {}
    kpis = _table(
        ["Dimension", "Value"],
        [
            ["GO array", f"{html.escape(str(go.get('array')))} v{html.escape(str(go.get('version')))}"],
            ["Docs", html.escape(str(go.get("docs")))],
            ["Digest", f"<code>{html.escape(str(go.get('digest'))[:24])}…</code>"],
            ["Source root", html.escape(str(surface.get("source_root") or "vendored snapshot"))],
            ["Mode", html.escape(str(surface.get("mode")))],
            ["Generated", html.escape(str(surface.get("generated")))],
        ],
    )

    caps = _table(
        ["Capability", "Route", "State", "Note"],
        [
            [
                html.escape(str(c.get("name"))),
                f"<code>{html.escape(str(c.get('route')))}</code>",
                chip(str(c.get("state"))),
                html.escape(str(c.get("note") or "")),
            ]
            for c in surface.get("capabilities") or []
        ],
    )

    waves = _table(
        ["Wave", "Repo", "Date", "State"],
        [
            [
                html.escape(str(w.get("id"))),
                html.escape(str(w.get("repo"))),
                html.escape(str(w.get("date"))),
                chip(str(w.get("state"))),
            ]
            for w in surface.get("waves") or []
        ],
    )

    parity = _table(
        ["IaaS dimension", "Expected", "Actual", "State"],
        [
            [
                html.escape(str(p.get("name"))),
                html.escape(str(p.get("expected"))),
                html.escape(str(p.get("actual"))),
                chip(str(p.get("state"))),
            ]
            for p in iaas.get("parity") or []
        ],
    )

    opens = _table(
        ["Open", "Item", "Owner"],
        [
            [html.escape(str(o.get("id"))), html.escape(str(o.get("item"))), html.escape(str(o.get("owner")))]
            for o in surface.get("open") or []
        ],
    )

    body = f"""
<h1>ECXI-AI surfaces</h1>
<p style="color:#8b8ba3">Server-rendered view of the same contract the GWT consoles read
(<code>/api/v1/ecxi-ai/surface</code>). Safe with JavaScript off; refreshed by <code>gwui render</code>.</p>
<h2>Array of record</h2>
{kpis}
<h2>Capabilities</h2>
{caps}
<h2>Productization waves</h2>
{waves}
<h2>IaaS parity (probe-graded)</h2>
{parity}
<h2>Open items</h2>
{opens}
"""
    out = SITE / "surfaces.html"
    SITE.mkdir(parents=True, exist_ok=True)
    out.write_text(page("Surfaces", body, "surfaces.html"), encoding="utf-8")
    (SITE / "data").mkdir(parents=True, exist_ok=True)
    (SITE / "data" / "surface.json").write_text(
        json.dumps({"surface": surface, "iaas": iaas}, indent=2) + "\n", encoding="utf-8"
    )
    return out


def render_index() -> Path:
    surface = snap.surface()
    cards = []
    for c in surface.get("capabilities") or []:
        route = str(c.get("route") or "")
        link = f'<a href="{html.escape(route)}">open</a>' if route.startswith("/") else "<span>—</span>"
        cards.append(
            '<div class="card">'
            f'<h3>{html.escape(str(c.get("name")))} {chip(str(c.get("state")))}</h3>'
            f'<p><code>{html.escape(route)}</code></p>'
            f'<p>{html.escape(str(c.get("note") or ""))}</p>'
            f"<p>{link}</p></div>"
        )
    body = f"""
<h1>ECXI-AI user interfaces</h1>
<p style="color:#8b8ba3">GWT consoles over a GET-only host, with a server-rendered fallback.
Every LIVE-looking control carries a draft or HITL badge; nothing here mutates an estate system.</p>
<div class="cards">{''.join(cards)}</div>
<h2>Start here</h2>
<ul>
  <li><a href="surfaces.html">Surfaces</a> — capability, wave and parity boards (server-rendered)</li>
  <li><a href="/console/ecxi-ai/">ECXI-AI console</a> — GWT module <code>ecxiai</code></li>
  <li><a href="/console/iaas/">IaaS console</a> — GWT module <code>ecxiiaas</code></li>
  <li><a href="uc-matrix.html">UC matrix</a> — use cases UC-AIUI-01..12</li>
  <li><a href="deploy.html">Deploy</a> — bash lanes, compile gate, Caddy HITL note</li>
</ul>
"""
    out = SITE / "index.html"
    out.write_text(page("Overview", body, "index.html"), encoding="utf-8")
    return out


def build_all() -> dict[str, Any]:
    docs = render_docs()
    surfaces = render_surfaces()
    index = render_index()
    return {
        "site": str(SITE),
        "pages": sorted(p.name for p in SITE.glob("*.html")),
        "docs_rendered": len(docs),
        "surfaces": str(surfaces),
        "index": str(index),
    }
