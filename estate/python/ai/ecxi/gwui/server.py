"""ECXI-AI UI host: serves the GWT war trees, the rendered site and the GET-only API.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Law: GET only. The one control that looks like a mutation (/api/v1/iaas/scaffold) is answered
403 hitl-required, and POST is refused on every path. Loopback bind by default.
"""

from __future__ import annotations

import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import unquote, urlparse

from . import ATTRIBUTION, __version__
from . import render as rnd
from . import reversed as rev
from . import snapshot as snap

ESTATE = snap.ESTATE

# route prefix -> (war dir, module id, root element id)
CONSOLES: dict[str, tuple[Path, str, str]] = {
    "/console/ecxi-ai": (ESTATE.parent / "user" / "ecxi-ai-console" / "war", "ecxiai", "ecxiai-root"),
    "/console/iaas": (ESTATE.parent / "user" / "ecxi-iaas-console" / "war", "ecxiiaas", "ecxiiaas-root"),
    "/console/g2i": (ESTATE.parent / "user" / "ecxi-g2i" / "war", "g2i", "g2i-root"),
}

API: dict[str, Callable[[], dict[str, Any]]] = {
    "/api/v1/ecxi-ai/surface": snap.surface,
    "/api/v1/iaas/status": snap.iaas_status,
    "/api/v1/routes": snap.routes,
    "/api/v1/ecxi-ai/reversed": rev.case,
    "/api/v1/ecxi-ai/reversed/cases": rev.cases,
    "/api/v1/ecxi-ai/reversed/doors": rev.doors,
}

SHIM = """(function(){
  var root=document.getElementById(%(root)s);
  if(!root){return;}
  var s=document.getElementById('ecxi-shim-css');
  if(!s){s=document.createElement('style');s.id='ecxi-shim-css';
    s.textContent='.shim{margin:1rem;padding:.8rem 1rem;border:1px solid #f59e0b;border-radius:10px;'+
      'background:#16120a;color:#f5d08a;font:13px/1.5 -apple-system,Segoe UI,Roboto,sans-serif}'+
      '.shim b{color:#f59e0b}.shim pre{white-space:pre-wrap;font-size:11px;color:#cfc6a8;max-height:40vh;overflow:auto}';
    document.head.appendChild(s);}
  var box=document.createElement('div');box.className='shim';
  box.innerHTML='<b>compiled GWT bundle absent</b> — %(module)s was authored but not compiled on this seat '+
    '(no JDK / GWT tools). This page is the read-only fallback: it reads %(api)s and renders the raw contract. '+
    'The server-rendered surfaces are at <a style="color:#f5d08a" href="/site/surfaces.html">/site/surfaces.html</a>. '+
    '<b>DRAFT ONLY · no mutation is possible from here.</b>';
  root.appendChild(box);
  fetch(%(api)s).then(function(r){return r.json();}).then(function(j){
    var pre=document.createElement('pre');pre.textContent=JSON.stringify(j,null,2);
    box.appendChild(pre);
  }).catch(function(e){
    var p=document.createElement('pre');p.textContent='host unreachable: '+e;box.appendChild(p);
  });
})();
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "ECXI-GWUI"
    sys_version = ""

    # --- helpers -------------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str, extra: dict[str, str] | None = None) -> None:
        self.send_response(code)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(body)))
        self.send_header("cache-control", "no-store")
        self.send_header("x-ecxi-attribution", ATTRIBUTION.encode("ascii", "ignore").decode())
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, code: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, indent=2, default=str).encode()
        self._send(code, raw, "application/json; charset=utf-8")

    def _text(self, code: int, text: str, ctype: str = "text/plain; charset=utf-8") -> None:
        self._send(code, text.encode(), ctype)

    def _safe(self, root: Path, rel: str) -> Path | None:
        try:
            p = (root / rel.lstrip("/")).resolve()
        except OSError:
            return None
        root_r = root.resolve()
        if p == root_r or root_r in p.parents:
            return p
        return None

    def _file(self, path: Path, ctype: str | None = None) -> None:
        if not path.is_file():
            self._json(404, {"status": 404, "error": "not-found", "path": path.name})
            return
        ctype = ctype or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self._send(200, path.read_bytes(), ctype)

    def _shim(self, route: str, module: str, root: str) -> None:
        js = SHIM % {
            "root": json.dumps(root),
            "module": module,
            "api": json.dumps("/api/v1/ecxi-ai/surface"),
        }
        self._send(200, js.encode(), "application/javascript; charset=utf-8")

    # --- verbs ---------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        path = unquote(urlparse(self.path).path)

        if path in ("/", "/index.html"):
            target = ESTATE / "site" / "index.html"
            if not target.is_file():
                rnd.build_all()
            return self._send(302, b"", "text/plain", {"location": "/site/index.html"})

        if path in API:
            return self._json(200, API[path]())

        if path.rstrip("/") in ("/api/v1/ecxi-ai/reversed/capture",
                                "/api/v1/ecxi-ai/reversed/capture/run"):
            return self._json(
                403,
                {
                    "status": 403,
                    "error": "hitl-required",
                    "detail": ("capturing a property teardown is a runbook with an order, not a "
                               "button: estate/bash/capture-reversed.sh <host> <case-id>"),
                    "draft_only": True,
                    "attribution": ATTRIBUTION,
                },
            )

        if path.rstrip("/") == "/api/v1/iaas/scaffold":
            return self._json(
                403,
                {
                    "status": 403,
                    "error": "hitl-required",
                    "detail": "scaffold execute is refused by contract; HITL in the owning service",
                    "draft_only": True,
                    "attribution": ATTRIBUTION,
                },
            )

        if path in ("/api/v1", "/api/v1/"):
            return self._json(
                200,
                {
                    "version": __version__,
                    "law": "GET only; mutations are HITL",
                    "routes": [
                        {"path": k, "method": "GET", "kind": "json"} for k in API
                    ]
                    + [{"path": "/api/v1/iaas/scaffold", "method": "GET", "kind": "refuse 403 hitl-required"}],
                },
            )

        if path.startswith("/api/"):
            return self._json(404, {"status": 404, "error": "no-such-route", "attribution": ATTRIBUTION})

        if path == "/site":
            return self._send(302, b"", "text/plain", {"location": "/site/index.html"})

        if path.startswith("/site/"):
            target = self._safe(ESTATE / "site", path[len("/site/"):])
            if target is None:
                return self._json(403, {"status": 403, "error": "path-refused"})
            return self._file(target)

        for prefix, (war, module, root) in CONSOLES.items():
            if path == prefix or path == prefix + "/":
                index = war / ("index.html" if (war / "index.html").is_file() else "")
                if index.is_file():
                    return self._file(index, "text/html; charset=utf-8")
                htmls = sorted(war.glob("*.html"))
                if htmls:
                    return self._file(htmls[0], "text/html; charset=utf-8")
                return self._json(404, {"status": 404, "error": "console-host-page-absent", "prefix": prefix})
            if path.startswith(prefix + "/"):
                rel = path[len(prefix) + 1:]
                if rel.endswith(".nocache.js"):
                    f = self._safe(war, rel)
                    if f is None or not f.is_file():
                        return self._shim(prefix, module, root)
                target = self._safe(war, rel)
                if target is None:
                    return self._json(403, {"status": 403, "error": "path-refused"})
                return self._file(target)

        return self._json(404, {"status": 404, "error": "not-found", "path": path})

    def do_HEAD(self) -> None:  # noqa: N802
        self.do_GET()

    def do_POST(self) -> None:  # noqa: N802
        path = unquote(urlparse(self.path).path)
        if path.rstrip("/") in ("/api/v1/iaas/scaffold", "/api/v1/iaas/scaffold/execute",
                                "/api/v1/ecxi-ai/reversed/capture"):
            return self._json(
                403,
                {
                    "status": 403,
                    "error": "hitl-required",
                    "detail": "POST refused by contract",
                    "draft_only": True,
                    "attribution": ATTRIBUTION,
                },
            )
        self._json(405, {"status": 405, "error": "GET-only-host", "path": path})

    def do_PUT(self) -> None:  # noqa: N802
        self._json(405, {"status": 405, "error": "GET-only-host"})

    def do_DELETE(self) -> None:  # noqa: N802
        self._json(405, {"status": 405, "error": "GET-only-host"})

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        print("[gwui]", format % args, file=sys.stderr)


def make_server(host: str = "127.0.0.1", port: int = 8770) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)


def serve(host: str = "127.0.0.1", port: int = 8770) -> None:
    built = rnd.build_all()
    httpd = make_server(host, port)
    print(
        f"ECXI-AI UI host · http://{host}:{port}/ · site pages={len(built['pages'])} "
        f"· consoles={','.join(CONSOLES)} · {ATTRIBUTION}"
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
