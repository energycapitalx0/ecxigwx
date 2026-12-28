package ai.ecxi.iaasui.client;

import ai.ecxi.ui.client.EcxiGet;
import ai.ecxi.ui.client.EcxiShell;
import ai.ecxi.ui.client.EcxiTable;
import ai.ecxi.ui.client.EcxiTokens;

import com.google.gwt.core.client.EntryPoint;
import com.google.gwt.dom.client.Element;
import com.google.gwt.event.dom.client.ClickEvent;
import com.google.gwt.event.dom.client.ClickHandler;
import com.google.gwt.json.client.JSONArray;
import com.google.gwt.json.client.JSONObject;
import com.google.gwt.json.client.JSONValue;
import com.google.gwt.user.client.DOM;
import com.google.gwt.user.client.ui.Button;
import com.google.gwt.user.client.ui.HTML;
import com.google.gwt.user.client.ui.Label;
import com.google.gwt.user.client.ui.RootPanel;
import com.google.gwt.user.client.ui.VerticalPanel;

/**
 * ECXI IaaS console — the GWT client over the IaaS facade.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 *
 * Reads GET /api/v1/iaas/status. The single scaffold control is a GET to a route the server
 * answers 403 hitl-required: the console can request a draft, it can never execute one. PHI
 * tokenize is shown REFUSED because the facade refuses it by contract.
 */
public class IaasConsoleEntry implements EntryPoint {

    private static final String STATUS = "/api/v1/iaas/status";
    private static final String SCAFFOLD = "/api/v1/iaas/scaffold";

    private final EcxiTable parity = new EcxiTable();
    private final Label status = EcxiShell.statusLine();
    private final Label hitl = new Label("no request issued");

    @Override
    public void onModuleLoad() {
        VerticalPanel root = EcxiShell.root();
        root.add(EcxiShell.header("ECXI IaaS console", "deep-integration surface", "DRAFT GATES"));

        com.google.gwt.user.client.ui.HorizontalPanel kp = EcxiShell.kpis();
        kp.add(EcxiShell.kpi("Facade", "k-facade"));
        kp.add(EcxiShell.kpi("Version", "k-version"));
        kp.add(EcxiShell.kpi("Parity", "k-parity"));
        kp.add(EcxiShell.kpi("PHI tokenize", "k-phi"));
        root.add(kp);

        parity.header(new String[] {"Dimension", "Expected", "Actual", "State"});
        root.add(EcxiShell.sectionTitle("Parity"));
        root.add(parity);

        root.add(EcxiShell.sectionTitle("Gates (HITL)"));
        VerticalPanel gateBox = new VerticalPanel();
        gateBox.getElement().setAttribute("style", "margin:0 1rem;padding:.7rem .9rem;border:1px solid "
                + EcxiTokens.LINE + ";border-radius:10px;background:" + EcxiTokens.CARD);
        gateBox.add(new HTML("<div style=\"color:" + EcxiTokens.MUTED + ";font-size:11px\">"
                + "Scaffold execute is refused by contract (403 hitl-required). "
                + "Billing, OCI and EXO stay STUB until owner GO.</div>"));
        Button b = new Button("Request scaffold (HITL)");
        b.getElement().setAttribute("style", "margin-top:.5rem;background:" + EcxiTokens.ACCENT
                + ";color:#fff;border:0;border-radius:8px;padding:6px 12px;font-weight:700;cursor:pointer");
        b.addClickHandler(new ClickHandler() {
            public void onClick(ClickEvent event) {
                requestScaffold();
            }
        });
        hitl.getElement().setAttribute("style", "color:" + EcxiTokens.MUTED + ";font-size:11px;padding-top:.4rem");
        gateBox.add(b);
        gateBox.add(hitl);
        root.add(gateBox);

        root.add(status);
        root.add(EcxiShell.footer(true, "iaas facade · GET only"));
        RootPanel.get("ecxiiaas-root").add(root);

        load();
    }

    private void load() {
        EcxiGet.json(STATUS, new EcxiGet.Handler() {
            public void onJson(JSONValue v) {
                JSONObject o = v.isObject();
                if (o == null) {
                    status.setText("status payload is not an object");
                    return;
                }
                set("k-facade", str(o, "status", "—"));
                set("k-version", str(o, "version", "—"));
                set("k-phi", str(o, "phi_tokenize", "REFUSED"));

                JSONArray arr = o.get("parity") == null ? null : o.get("parity").isArray();
                parity.clearRows();
                int ok = 0;
                if (arr != null) {
                    for (int i = 0; i < arr.size(); i++) {
                        JSONObject row = arr.get(i).isObject();
                        if (row == null) {
                            continue;
                        }
                        String state = str(row, "state", "—");
                        if ("LIVE".equalsIgnoreCase(state) || "OK".equalsIgnoreCase(state)) {
                            ok++;
                        }
                        parity.addRow(new String[] {
                                str(row, "name", ""), str(row, "expected", ""),
                                str(row, "actual", ""), state});
                    }
                    set("k-parity", ok + "/" + arr.size());
                }
                status.setText("source " + STATUS + " · read-only");
            }

            public void onError(String message) {
                status.setText("UNREACHABLE · " + message + " · no claims rendered");
            }
        });
    }

    private void requestScaffold() {
        EcxiGet.json(SCAFFOLD, new EcxiGet.Handler() {
            public void onJson(JSONValue v) {
                JSONObject o = v.isObject();
                hitl.setText("answered: " + (o == null ? "?" : str(o, "error", str(o, "status", "?")))
                        + " — execute stays HITL");
            }

            public void onError(String message) {
                hitl.setText("refused by contract: " + message + " (expected 403 hitl-required)");
            }
        });
    }

    private void set(String id, String v) {
        Element e = DOM.getElementById(id);
        if (e != null) {
            e.setInnerText(v);
        }
    }

    private static String str(JSONObject o, String key, String fallback) {
        JSONValue v = o == null ? null : o.get(key);
        if (v == null || v.isString() == null) {
            return fallback;
        }
        return v.isString().stringValue();
    }
}
