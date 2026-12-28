package ai.ecxi.g2i.client;

import com.google.gwt.core.client.EntryPoint;
import com.google.gwt.core.client.GWT;
import com.google.gwt.http.client.Request;
import com.google.gwt.http.client.RequestBuilder;
import com.google.gwt.http.client.RequestCallback;
import com.google.gwt.http.client.RequestException;
import com.google.gwt.http.client.Response;
import com.google.gwt.json.client.JSONArray;
import com.google.gwt.json.client.JSONObject;
import com.google.gwt.json.client.JSONParser;
import com.google.gwt.json.client.JSONValue;
import com.google.gwt.user.client.ui.FlexTable;
import com.google.gwt.user.client.ui.HTML;
import com.google.gwt.user.client.ui.HorizontalPanel;
import com.google.gwt.user.client.ui.Label;
import com.google.gwt.user.client.ui.RootPanel;
import com.google.gwt.user.client.ui.VerticalPanel;

/**
 * ECXI G2I console — the GWT client for the Google to Infomaniak migration plane.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 *
 * Reads the OE JSON (never a secret: the OE holds no token in any payload this console fetches)
 * and renders migration rows, destination products and cutover readiness. Every mutation is HITL
 * in the OE; this client only issues GETs, and it says so in the footer.
 */
public class G2iEntry implements EntryPoint {

    private static final String BRAND = "ECXI";
    private static final String ACCENT = "#3300D9";
    private static final String ATTRIBUTION = "POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC";

    private final VerticalPanel root = new VerticalPanel();
    private final FlexTable rows = new FlexTable();
    private final Label status = new Label("loading…");

    @Override
    public void onModuleLoad() {
        root.setWidth("100%");
        root.add(header());
        root.add(kpis());
        root.add(sectionTitle("Migration rows"));
        root.add(rows);
        root.add(status);
        root.add(new HTML("<div style=\"margin-top:1.2rem;padding-top:.6rem;border-top:1px solid #242434;"
                + "color:#8b8ba3;font-size:11px\"><b style=\"color:" + ACCENT + "\">" + ATTRIBUTION
                + "</b> · read-only console · live_mutate=false · live_dns_write=false</div>"));
        RootPanel.get("g2i-root").add(root);

        rows.setCellSpacing(0);
        rows.setWidth("100%");
        rows.getRowFormatter().addStyleName(0, "g2i-th");
        load();
    }

    private HTML header() {
        return new HTML("<div style=\"display:flex;align-items:center;gap:10px;padding:.7rem 1rem;"
                + "border-bottom:1px solid #242434;background:#12121c\">"
                + "<span style=\"display:inline-block;width:26px;height:26px;line-height:26px;"
                + "text-align:center;border-radius:7px;background:" + ACCENT
                + ";color:#fff;font-weight:800;font-size:11px\">EX</span>"
                + "<span style=\"background:" + ACCENT + ";color:#fff;border-radius:999px;"
                + "padding:1px 8px;font-size:10px;font-weight:700\">ECXI OE</span>"
                + "<b style=\"color:#e8e8f0\">G2I console</b>"
                + "<span style=\"color:#8b8ba3;font-size:11px\">Google to Infomaniak migration</span>"
                + "</div>");
    }

    private HorizontalPanel kpis() {
        HorizontalPanel p = new HorizontalPanel();
        p.setSpacing(8);
        p.add(kpi("Rows", "k-rows", "—"));
        p.add(kpi("Mapped", "k-mapped", "—"));
        p.add(kpi("Products", "k-products", "—"));
        p.add(kpi("Cutover", "k-cutover", "REFUSED"));
        return p;
    }

    private HTML kpi(String label, String id, String value) {
        return new HTML("<div style=\"background:#12121c;border:1px solid #242434;border-radius:12px;"
                + "padding:.7rem .9rem;min-width:120px\"><div style=\"color:#8b8ba3;font-size:11px\">"
                + label + "</div><div id=\"" + id + "\" style=\"font-size:18px;color:#e8e8f0;font-weight:700\">"
                + value + "</div></div>");
    }

    private HTML sectionTitle(String t) {
        return new HTML("<h3 style=\"margin:1rem 1rem .4rem;font-size:13px;color:#e8e8f0\">" + t + "</h3>");
    }

    // ------------------------------------------------------------------ data
    private void load() {
        get("/api/v1/g2i-cutover", new RequestCallback() {
            @Override
            public void onResponseReceived(Request r, Response resp) {
                if (resp.getStatusCode() != 200) {
                    status.setText("cutover unavailable: HTTP " + resp.getStatusCode());
                    return;
                }
                JSONValue v = JSONParser.parseStrict(resp.getText());
                JSONObject data = dataOf(v);
                if (data == null) {
                    status.setText("cutover payload shape unexpected");
                    return;
                }
                JSONObject counts = obj(data, "status_counts");
                int mapped = (int) num(counts, "MAPPED");
                setKpi("k-rows", String.valueOf((int) num(data, "rows_n")));
                setKpi("k-mapped", String.valueOf(mapped));
                setKpi("k-products", String.valueOf((int) num(data, "products_n")));
                setKpi("k-cutover", bool(data, "cutover_permitted") ? "PERMITTED" : "REFUSED");
                JSONArray products = arr(data, "products");
                renderRows(products);
                status.setText("loaded " + products.size() + " destination products · "
                        + data.get("ts").isString().stringValue());
            }

            @Override
            public void onError(Request r, Throwable e) {
                status.setText("cutover request failed: " + e.getMessage());
            }
        });
    }

    private void renderRows(JSONArray products) {
        String[] head = {"Product", "Infomaniak", "Google source", "Rows", "Status", ""};
        for (int c = 0; c < head.length; c++) {
            rows.setText(0, c, head[c]);
        }
        for (int i = 0; i < products.size(); i++) {
            JSONObject p = products.get(i).isObject();
            if (p == null) continue;
            int r = i + 1;
            rows.setText(r, 0, str(p, "name"));
            rows.setText(r, 1, str(p, "ik_service"));
            rows.setText(r, 2, join(arr(p, "google_refs")));
            rows.setText(r, 3, String.valueOf((int) num(p, "rows_n")));
            rows.setText(r, 4, join(arr(p, "statuses")));
            String surface = str(p, "surface");
            rows.setHTML(r, 5, "<a href=\"" + surface + "\" style=\"color:" + ACCENT + "\">open</a>");
        }
    }

    private void setKpi(String id, String value) {
        com.google.gwt.dom.client.Element el = com.google.gwt.dom.client.Document.get().getElementById(id);
        if (el != null) {
            el.setInnerText(value);
        }
    }

    private void get(String path, RequestCallback cb) {
        RequestBuilder rb = new RequestBuilder(RequestBuilder.GET, path);
        rb.setHeader("Accept", "application/json");
        try {
            rb.sendRequest(null, cb);
        } catch (RequestException e) {
            status.setText("request error: " + e.getMessage());
        }
    }

    // ------------------------------------------------------------------ json helpers
    private static JSONObject dataOf(JSONValue v) {
        JSONObject o = v.isObject();
        if (o == null) return null;
        JSONValue d = o.get("data");
        return d != null && d.isObject() != null ? d.isObject() : o;
    }

    private static JSONObject obj(JSONObject o, String k) {
        JSONValue v = o == null ? null : o.get(k);
        return v == null ? null : v.isObject();
    }

    private static JSONArray arr(JSONObject o, String k) {
        JSONValue v = o == null ? null : o.get(k);
        return v == null || v.isArray() == null ? new JSONArray() : v.isArray();
    }

    private static double num(JSONObject o, String k) {
        JSONValue v = o == null ? null : o.get(k);
        return v == null || v.isNumber() == null ? 0d : v.isNumber().doubleValue();
    }

    private static boolean bool(JSONObject o, String k) {
        JSONValue v = o == null ? null : o.get(k);
        return v != null && v.isBoolean() != null && v.isBoolean().booleanValue();
    }

    private static String str(JSONObject o, String k) {
        JSONValue v = o == null ? null : o.get(k);
        return v == null || v.isString() == null ? "" : v.isString().stringValue();
    }

    private static String join(JSONArray a) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < a.size(); i++) {
            if (a.get(i).isString() == null) continue;
            if (sb.length() > 0) sb.append(", ");
            sb.append(a.get(i).isString().stringValue());
        }
        return sb.toString();
    }
}
