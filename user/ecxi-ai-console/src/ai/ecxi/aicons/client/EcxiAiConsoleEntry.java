package ai.ecxi.aicons.client;

import ai.ecxi.ui.client.EcxiGet;
import ai.ecxi.ui.client.EcxiShell;
import ai.ecxi.ui.client.EcxiTable;

import com.google.gwt.core.client.EntryPoint;
import com.google.gwt.dom.client.Element;
import com.google.gwt.json.client.JSONArray;
import com.google.gwt.json.client.JSONObject;
import com.google.gwt.json.client.JSONValue;
import com.google.gwt.user.client.DOM;
import com.google.gwt.user.client.ui.Label;
import com.google.gwt.user.client.ui.RootPanel;
import com.google.gwt.user.client.ui.VerticalPanel;

/**
 * ECXI-AI estate console — the GWT client for the ECXI-AI product plane.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 *
 * Reads GET /api/v1/ecxi-ai/surface only (snapshot built by the estate host from the GO array,
 * productization waves and registers). No token is embedded, no mutation is issued: every launch
 * and every gate stays HITL in the owning service and is therefore rendered as a DRAFT chip.
 */
public class EcxiAiConsoleEntry implements EntryPoint {

    private static final String SRC = "/api/v1/ecxi-ai/surface";

    private final EcxiTable caps = new EcxiTable();
    private final EcxiTable waves = new EcxiTable();
    private final EcxiTable seats = new EcxiTable();
    private final Label status = EcxiShell.statusLine();

    private boolean draftOnly = true;
    private String mode = "snapshot";

    @Override
    public void onModuleLoad() {
        VerticalPanel root = EcxiShell.root();
        root.add(EcxiShell.header("ECXI-AI console", "governed product plane", "READ-ONLY"));
        com.google.gwt.user.client.ui.HorizontalPanel kp = EcxiShell.kpis();
        kp.add(EcxiShell.kpi("Array", "k-array"));
        kp.add(EcxiShell.kpi("Docs", "k-docs"));
        kp.add(EcxiShell.kpi("Lanes", "k-lanes"));
        kp.add(EcxiShell.kpi("Capabilities", "k-caps"));
        root.add(kp);

        caps.header(new String[] {"Capability", "Route", "State"});
        waves.header(new String[] {"Wave", "Repo", "State"});
        seats.header(new String[] {"Seat", "Role", "State"});

        root.add(EcxiShell.sectionTitle("Capabilities"));
        root.add(caps);
        root.add(EcxiShell.sectionTitle("Productization waves"));
        root.add(waves);
        root.add(EcxiShell.sectionTitle("Seats"));
        root.add(seats);
        root.add(status);
        root.add(EcxiShell.footer(true, mode));
        RootPanel.get("ecxiai-root").add(root);

        load();
    }

    private void load() {
        EcxiGet.json(SRC, new EcxiGet.Handler() {
            public void onJson(JSONValue value) {
                try {
                    render(value.isObject());
                    status.setText("source " + SRC + " · " + mode);
                } catch (RuntimeException e) {
                    status.setText("render failed: " + e.getMessage());
                }
            }

            public void onError(String message) {
                status.setText("UNREACHABLE · " + message + " · showing no claims");
            }
        });
    }

    private void render(JSONObject o) {
        if (o == null) {
            status.setText("surface payload is not an object");
            return;
        }
        draftOnly = bool(o, "draft_only", true);
        mode = str(o, "mode", "snapshot");

        JSONObject go = o.get("go") == null ? null : o.get("go").isObject();
        if (go != null) {
            setKpi("k-array", str(go, "array", "GO-ECXI-AI") + " v" + str(go, "version", "?"));
            setKpi("k-docs", str(go, "docs", "—"));
            JSONArray lanes = go.get("lanes") == null ? null : go.get("lanes").isArray();
            if (lanes != null && lanes.size() > 0) {
                getEl("k-lanes").setInnerText(String.valueOf(lanes.size()));
            }
        }

        fill(caps, o, "capabilities", new String[] {"id", "name", "route", "state"});
        fill(waves, o, "waves", new String[] {"id", "repo", "date", "state"});
        fill(seats, o, "seats", new String[] {"id", "persona", "role", "state"});

        JSONArray caps_ = o.get("capabilities") == null ? null : o.get("capabilities").isArray();
        if (caps_ != null) {
            setKpi("k-caps", String.valueOf(caps_.size()));
        }
    }

    private static void fill(EcxiTable t, JSONObject o, String key, String[] fields) {
        JSONArray arr = o.get(key) == null ? null : o.get(key).isArray();
        t.clearRows();
        if (arr == null) {
            return;
        }
        for (int i = 0; i < arr.size(); i++) {
            JSONObject row = arr.get(i).isObject();
            if (row == null) {
                continue;
            }
            String[] cells = new String[fields.length];
            for (int f = 0; f < fields.length; f++) {
                cells[f] = str(row, fields[f], "");
            }
            t.addRow(cells);
        }
    }

    private void setKpi(String id, String value) {
        Element e = getEl(id);
        if (e != null) {
            e.setInnerText(value);
        }
    }

    private Element getEl(String id) {
        return DOM.getElementById(id);
    }

    private static String str(JSONObject o, String key, String fallback) {
        JSONValue v = o == null ? null : o.get(key);
        if (v == null || v.isString() == null) {
            return fallback;
        }
        return v.isString().stringValue();
    }

    private static boolean bool(JSONObject o, String key, boolean fallback) {
        JSONValue v = o == null ? null : o.get(key);
        if (v == null || v.isBoolean() == null) {
            return fallback;
        }
        return v.isBoolean().booleanValue();
    }
}
