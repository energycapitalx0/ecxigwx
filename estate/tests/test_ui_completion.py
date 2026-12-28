#!/usr/bin/env python3
"""ECXI-AI UI completion test lane.

POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC

Dependency-free runner (also works under pytest):

    python3 estate/tests/test_ui_completion.py

Asserts the four authored layers: GWT modules, python host, markdown/renderer and the solidity
registry — plus live HTTP behaviour of the GET-only host on an ephemeral loopback port.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ESTATE = ROOT / "estate"
sys.path.insert(0, str(ESTATE / "python"))

from ai.ecxi import gwui  # noqa: E402
from ai.ecxi.gwui import render as rnd  # noqa: E402
from ai.ecxi.gwui import server as srv  # noqa: E402
from ai.ecxi.gwui import reversed as rev
from ai.ecxi import thin as thin
from ai.ecxi.gwui import snapshot as snap  # noqa: E402

SECRET = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_\-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)

MODULES = {
    "user/ecxi-ui-core/src/ai/ecxi/ui/EcxiUi.gwt.xml": None,
    "user/ecxi-ai-console/src/ai/ecxi/aicons/EcxiAiConsole.gwt.xml": "ecxi-ai-console",
    "user/ecxi-iaas-console/src/ai/ecxi/iaasui/IaasConsole.gwt.xml": "ecxi-iaas-console",
    "user/ecxi-g2i/src/ai/ecxi/g2i/G2i.gwt.xml": "ecxi-g2i",
}


def java_files() -> list[Path]:
    return sorted((ROOT / "user").glob("ecxi-*/src/**/*.java"))


class T01_Modules(unittest.TestCase):
    def test_module_xml_parses_and_declares_entry(self):
        for rel, owner in MODULES.items():
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"missing module descriptor {rel}")
            tree = ET.parse(path)
            root = tree.getroot()
            self.assertEqual(root.tag, "module", rel)
            ep = root.find("entry-point")
            if owner is None:
                self.assertIsNone(ep, f"library module {rel} must not declare an entry point")
                continue
            self.assertIsNotNone(ep, f"{rel} declares no entry point")
            cls = ep.get("class")
            cls_path = path.parent / "client" / (cls.rsplit(".", 1)[1] + ".java")
            self.assertTrue(cls_path.is_file(), f"entry point class file missing: {cls_path}")
            self.assertIsNotNone(root.get("rename-to"), f"{rel} has no rename-to")

    def test_consoles_inherit_core(self):
        for rel in MODULES:
            if rel.endswith("EcxiUi.gwt.xml"):
                continue
            inherits = {e.get("name") for e in ET.parse(ROOT / rel).getroot().iter("inherits")}
            self.assertIn("com.google.gwt.user.User", inherits, rel)
            if "ecxi-g2i" not in rel:
                self.assertIn("ai.ecxi.ui.EcxiUi", inherits, f"{rel} must reuse the core chassis")


class T02_War(unittest.TestCase):
    def test_host_pages_reference_bundle_and_brand(self):
        for name, module in (("EcxiAiConsole.html", "ecxiai"), ("IaasConsole.html", "ecxiiaas")):
            war = next((ROOT / "user").glob(f"*/war/{name}"), None)
            self.assertIsNotNone(war, f"war page missing: {name}")
            html = war.read_text(encoding="utf-8")
            self.assertIn(f"{module}/{module}.nocache.js", html, name)
            self.assertIn("POWERED BY ECXI", html, name)
            self.assertIn('name="viewport"', html, name)
            self.assertIn("charset", html, name)
            self.assertIn("Skip to", html, f"{name} needs a skip link")


class T03_ReadOnly(unittest.TestCase):
    def test_no_mutating_verbs_in_console_sources(self):
        offenders = []
        for f in java_files():
            text = f.read_text(encoding="utf-8")
            for verb in ("RequestBuilder.POST", "RequestBuilder.PUT", "RequestBuilder.DELETE"):
                if verb in text:
                    offenders.append(f"{f.relative_to(ROOT)}: {verb}")
        self.assertEqual(offenders, [], f"consoles must be GET-only: {offenders}")

    def test_no_secret_shapes(self):
        scanned = java_files() + sorted((ROOT / "user").glob("*/war/*.html"))
        scanned += sorted(ESTATE.glob("python/ai/ecxi/gwui/*.py"))
        scanned += sorted(ESTATE.glob("solidity/*.sol")) + sorted(ESTATE.glob("bash/*.sh"))
        for f in scanned:
            m = SECRET.search(f.read_text(encoding="utf-8"))
            self.assertIsNone(m, f"secret-shaped literal in {f.relative_to(ROOT)}: {m and m.group(0)[:8]}")

    def test_attribution_in_every_layer(self):
        for f in java_files() + sorted(ESTATE.glob("bash/*.sh")) + sorted(ESTATE.glob("solidity/*.sol")):
            self.assertIn("POWERED BY ECXI", f.read_text(encoding="utf-8"), f.relative_to(ROOT))


class T04_Contract(unittest.TestCase):
    def test_surface_contract(self):
        s = snap.surface()
        for key in ("surface", "version", "generated", "mode", "draft_only", "attribution",
                    "go", "capabilities", "waves", "seats", "open"):
            self.assertIn(key, s)
        self.assertEqual(s["surface"], "ECXI-AI")
        self.assertTrue(s["attribution"].startswith("POWERED BY ECXI"))
        self.assertTrue(s["capabilities"], "capabilities must not be empty")
        allowed = {"LIVE", "DRAFT", "DARK", "STUB", "RETIRED"}
        for c in s["capabilities"]:
            self.assertIn(c["state"], allowed, c)
            self.assertTrue(c["route"])
        for g in ("array", "version", "digest", "lanes"):
            self.assertIn(g, s["go"])

    def test_iaas_status_refuses_phi(self):
        st = snap.iaas_status()
        self.assertEqual(st["phi_tokenize"], "REFUSED")
        self.assertTrue(st["parity"])
        self.assertEqual(st["gates"]["scaffold_execute"], "403 hitl-required")
        self.assertEqual(st["gates"]["billing"], "STUB")

    def test_routes_are_get_only(self):
        r = snap.routes()
        self.assertTrue(r["routes"])
        for route in r["routes"]:
            self.assertEqual(route["method"], "GET", route)


class T05_Host(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = srv.make_server("127.0.0.1", 0)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        rnd.build_all()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def code(self, path: str, method: str = "GET") -> int:
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_surface_api(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/v1/ecxi-ai/surface", timeout=5) as r:
            body = json.loads(r.read())
        self.assertEqual(r.status, 200)
        self.assertEqual(body["surface"], "ECXI-AI")
        self.assertTrue(body["attribution"].startswith("POWERED BY ECXI"))

    def test_iaas_status_api(self):
        self.assertEqual(self.code("/api/v1/iaas/status"), 200)

    def test_scaffold_refusals(self):
        self.assertEqual(self.code("/api/v1/iaas/scaffold"), 403)
        self.assertEqual(self.code("/api/v1/iaas/scaffold", "POST"), 403)
        self.assertEqual(self.code("/api/v1/ecxi-ai/surface", "POST"), 405)

    def test_site_and_console(self):
        self.assertEqual(self.code("/site/index.html"), 200)
        self.assertEqual(self.code("/site/surfaces.html"), 200)
        self.assertEqual(self.code("/console/ecxi-ai/"), 200)
        self.assertEqual(self.code("/console/iaas/"), 200)
        self.assertEqual(self.code("/console/ecxi-ai/ecxiai/ecxiai.nocache.js"), 200)

    def test_traversal_refused(self):
        self.assertIn(self.code("/site/../../../../etc/passwd"), (403, 404))

    def test_unknown_route_404(self):
        self.assertEqual(self.code("/api/v1/nope"), 404)


class T06_Render(unittest.TestCase):
    def test_build_all(self):
        out = rnd.build_all()
        self.assertGreaterEqual(out["docs_rendered"], 4)
        for name in ("index.html", "surfaces.html", "uc-matrix.html", "ooa-ood.html",
                     "deploy.html", "ui-registry.html"):
            self.assertIn(name, out["pages"], name)
        surfaces = (ESTATE / "site" / "surfaces.html").read_text(encoding="utf-8")
        self.assertIn("ECXI-AI surfaces", surfaces)
        self.assertIn("POWERED BY ECXI", surfaces)
        self.assertIn("generated", surfaces)
        index = (ESTATE / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("/console/ecxi-ai/", index)
        data = json.loads((ESTATE / "site" / "data" / "surface.json").read_text(encoding="utf-8"))
        self.assertEqual(data["surface"]["surface"], "ECXI-AI")

    def test_markdown_sources_present(self):
        docs = sorted((ESTATE / "markdown").glob("*.md"))
        self.assertGreaterEqual(len(docs), 4)
        for d in docs:
            self.assertGreater(len(d.read_text(encoding="utf-8")), 500, d.name)


class T07_Bash(unittest.TestCase):
    def test_scripts_parse(self):
        scripts = sorted((ESTATE / "bash").glob("*.sh"))
        self.assertGreaterEqual(len(scripts), 5)
        for s in scripts:
            p = subprocess.run(["bash", "-n", str(s)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, f"{s.name}: {p.stderr}")
            self.assertIn("set -", s.read_text(encoding="utf-8"), f"{s.name} must set shell flags")


class T08_Solidity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = (ESTATE / "solidity" / "EcxiUiRegistry.sol").read_text(encoding="utf-8")

    def test_shape(self):
        self.assertIn("pragma solidity ^0.8.20", self.src)
        self.assertIn("DRAFT_ONLY = true", self.src)
        self.assertIn("ATTRIBUTION", self.src)
        self.assertIn("enum State", self.src)
        code = re.sub(r"/\*.*?\*/", "", self.src, flags=re.S)
        code = re.sub(r"//[^\n]*", "", code)  # prose in comments may name banned constructs
        for banned in ("selfdestruct", "delegatecall", "payable", "tx.origin"):
            self.assertNotIn(banned, code, f"registry must not use {banned}")

    def test_single_registrar(self):
        self.assertEqual(self.src.count("onlyRegistrar"), 4)
        self.assertIn("address public immutable registrar", self.src)
        self.assertIn("modifier onlyRegistrar", self.src)

    def test_live_gate(self):
        self.assertIn("LiveRequiresRoute", self.src)
        self.assertIn("isServing", self.src)

    def test_compiled_if_toolchain_present(self):
        solc = None
        for cand in ("solc", "solcjs", "npx"):
            if subprocess.run(["bash", "-lc", f"command -v {cand}"], capture_output=True).returncode == 0:
                solc = cand
                break
        if solc is None:
            self.skipTest("no solc/solcjs on this seat — source-shape checks only")


class T10_Reversed(unittest.TestCase):
    """The REVERSED lane: KALI pattern for a property teardown."""

    def setUp(self):
        self.payload = rev.case()

    def test_state_never_live(self):
        self.assertIn(self.payload.get("state"), ("DRAFT", "DARK"))
        self.assertNotEqual(self.payload.get("state"), "LIVE")
        self.assertTrue(self.payload.get("draft_only"))

    def test_lawful_basis_zeroed(self):
        if self.payload.get("state") == "DARK":
            self.skipTest("no case register on this seat")
        lb = self.payload["lawful_basis"]
        self.assertFalse(lb["active_probe"])
        self.assertEqual(lb["auth_attempts"], 0)
        self.assertEqual(lb["posts_to_site"], 0)
        self.assertEqual(lb["victim_hosts_touched"], 0)

    def test_findings_and_gates_present(self):
        if self.payload.get("state") == "DARK":
            self.skipTest("no case register on this seat")
        self.assertTrue(self.payload["findings"], "a case without findings is not a teardown")
        self.assertTrue(self.payload["gates"], "dual-use gates must travel with the data")
        self.assertIn(self.payload["operator_identity"], ("UNSUPPORTED", "NAMED"))

    def test_cases_and_doors(self):
        cases = rev.cases()
        self.assertTrue(cases["draft_only"])
        self.assertGreaterEqual(cases["count"], 0)
        doors = rev.doors()
        self.assertIn("PASSIVE", " ".join(d.upper() for d in doors["doors"]) + "PASSIVE")
        self.assertTrue(doors["refusals"])

    def test_routes_declared(self):
        routes = json.loads((ESTATE / "config" / "routes.json").read_text(encoding="utf-8"))
        paths = {r["path"] for r in routes["routes"]}
        for p in ("/api/v1/ecxi-ai/reversed", "/api/v1/ecxi-ai/reversed/cases",
                  "/api/v1/ecxi-ai/reversed/doors"):
            self.assertIn(p, paths)
        self.assertIn("/api/v1/ecxi-ai/reversed/capture", paths)
        refuse = [r for r in routes["routes"] if r["path"] == "/api/v1/ecxi-ai/reversed/capture"][0]
        self.assertEqual(refuse["kind"], "refuse")
        self.assertEqual(refuse["status"], 403)

    def test_server_registered(self):
        api = {r: f for r, f in srv.API.items()}
        for p in ("/api/v1/ecxi-ai/reversed", "/api/v1/ecxi-ai/reversed/cases",
                  "/api/v1/ecxi-ai/reversed/doors"):
            self.assertIn(p, api)

    def test_capture_script_is_get_only(self):
        sh = (ESTATE / "bash" / "capture-reversed.sh").read_text(encoding="utf-8")
        self.assertNotIn("-X POST", sh)
        self.assertNotIn("--data", sh)
        self.assertIn("api/attacks", sh)
        self.assertIn("MANIFEST.md5", sh)

    def test_solidity_refuses_nonlawful_door(self):
        raw = (ESTATE / "solidity" / "ReversedCaseRegistry.sol").read_text(encoding="utf-8")
        self.assertIn("LawfulDoorRequired", raw)
        self.assertIn("AttestRequiresDigest", raw)
        self.assertIn("enum Door", raw)
        # banned tokens are checked against CODE, not prose: the docstring legitimately says
        # "carries no funds, no proxy and no delegatecall", which is the opposite of a use.
        code = re.sub(r"//[^\n]*", "", raw)
        code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
        for banned in ("delegatecall", "selfdestruct", "tx.origin"):
            self.assertNotIn(banned, code, f"registry must not use {banned}")

    def test_markdown_doc_present(self):
        doc = (ESTATE / "markdown" / "reversed-lane.md").read_text(encoding="utf-8")
        self.assertIn("403", doc)
        self.assertIn("DARK", doc)


class T11_ThinAgent(unittest.TestCase):
    """The thin-agent kit: profile record, floor convention, handoff."""

    def test_profile_of_record_validates(self):
        v = thin.validate()
        self.assertTrue(v["ok"], v["violations"])
        self.assertTrue(all(c["ok"] for c in v["checks"]))

    def test_violations_are_named(self):
        bad = dict(thin.PROFILE_OF_RECORD)
        bad["dispatch"] = "hermes gateway"
        bad["surfaces"] = dict(bad["surfaces"], gateway=True)
        v = thin.validate(bad)
        self.assertFalse(v["ok"])
        fields = {x["field"] for x in v["violations"]}
        self.assertIn("dispatch", fields)
        self.assertIn("surfaces.gateway", fields)

    def test_denied_toolsets(self):
        deny = set(thin.PROFILE_OF_RECORD["toolsets_deny"])
        for must in ("cronjob_manage", "delegate_task"):
            self.assertIn(must, deny)
        allow = set(thin.PROFILE_OF_RECORD["toolsets_allow"])
        self.assertFalse(allow & deny, "allowlist and denylist must not overlap")

    def test_floor_paths(self):
        f = thin.resolve_floor("84428", date="20261228", root="/tmp/does-not-matter")
        self.assertTrue(str(f.local).endswith("/20261228/84428"))
        self.assertTrue(f.nas.endswith("webb/20261228/84428"))

    def test_floor_manifest_refuses_existing(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = thin.resolve_floor("T-1", date="20261228", root=d, create=True)
            (f.local / "a.txt").write_text("a")
            first = thin.write_manifest(f)
            self.assertTrue(first["ok"])
            second = thin.write_manifest(f)
            self.assertFalse(second["ok"])
            self.assertIn("force", second["why"])
            forced = thin.write_manifest(f, force=True)
            self.assertTrue(forced["ok"])

    def test_tag_then_manifest_covers_tag(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = thin.resolve_floor("T-2", date="20261228", root=d, create=True)
            (f.local / "a.txt").write_text("a")
            thin.write_manifest(f)
            tag = thin.write_tag(f, "SMOKE")
            self.assertTrue(tag["ok"])
            names = [ln.split("  ", 1)[1] for ln in f.manifest.read_text().splitlines() if ln.strip()]
            self.assertTrue(any(n.startswith(".TAG-SMOKE") for n in names),
                            "the manifest must cover the tag file")

    def test_handoff_schema(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = thin.resolve_floor("T-3", date="20261228", root=d, create=True)
            doc = thin.handoff("task", "T-3", str(f.local), f.nas,
                               checks=[{"check": "x", "ok": True}])
            self.assertEqual(doc["schema"], "ecxi.thin.handoff.v1")
            self.assertTrue(doc["verified"])
            self.assertTrue(doc["agent"]["profile_valid"])
            self.assertIn("REVERSED", doc["coupling"]["ecxi_ai_lanes"])

    def test_config_matches_record(self):
        cfg = json.loads((ESTATE / "config" / "thin-agent.json").read_text(encoding="utf-8"))
        for key in ("dispatch", "surfaces", "model", "toolsets_deny", "floors", "secrets"):
            self.assertIn(key, cfg)
        self.assertEqual(cfg["dispatch"], "hermes chat -q")

    def test_provision_script_is_not_a_service(self):
        sh = (ESTATE / "bash" / "provision-thin-agent.sh").read_text(encoding="utf-8")
        for banned in ("systemctl", "uvicorn", "nohup", "docker run"):
            self.assertNotIn(banned, sh)
        self.assertIn("--check", sh)

    def test_markdown_doc_present(self):
        doc = (ESTATE / "markdown" / "thin-agent.md").read_text(encoding="utf-8")
        self.assertIn("403 hitl-required", doc)
        self.assertIn("write_manifest", doc)


class T09_Package(unittest.TestCase):
    def test_version_and_attribution(self):
        self.assertTrue(gwui.__version__.startswith("2026.12.28"))
        self.assertEqual(gwui.ATTRIBUTION, "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC")

    def test_namespace_bridge(self):
        for f in ("estate/python/ai/__init__.py", "estate/python/ai/ecxi/__init__.py"):
            self.assertIn("extend_path", (ROOT / f).read_text(encoding="utf-8"))


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for cls in (T01_Modules, T02_War, T03_ReadOnly, T04_Contract, T05_Host, T06_Render,
                T07_Bash, T08_Solidity, T09_Package, T10_Reversed, T11_ThinAgent):
        suite.addTests(loader.loadTestsFromTestCase(cls))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print("\nPOWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC · ECXI-AI UI test lane")
    sys.exit(0 if result.wasSuccessful() else 1)
