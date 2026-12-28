package ai.ecxi.ui.client;

import com.google.gwt.user.client.ui.HTML;
import com.google.gwt.user.client.ui.HorizontalPanel;
import com.google.gwt.user.client.ui.Label;
import com.google.gwt.user.client.ui.VerticalPanel;

/**
 * Console chassis: brand header, KPI strip, section titles, status line, attribution footer.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 */
public final class EcxiShell {

    private EcxiShell() {
    }

    public static HTML header(String product, String subtitle, String modeBadge) {
        return new HTML("<div style=\"display:flex;align-items:center;gap:10px;padding:.7rem 1rem;"
                + "border-bottom:1px solid " + EcxiTokens.LINE + ";background:" + EcxiTokens.CARD + "\">"
                + "<span style=\"display:inline-block;width:26px;height:26px;line-height:26px;"
                + "text-align:center;border-radius:7px;background:" + EcxiTokens.ACCENT
                + ";color:#fff;font-weight:800;font-size:11px\">EX</span>"
                + "<b style=\"color:" + EcxiTokens.TEXT + ";font-size:15px\">" + esc(product) + "</b>"
                + "<span style=\"color:" + EcxiTokens.MUTED + ";font-size:11px\">" + esc(subtitle) + "</span>"
                + (modeBadge == null || modeBadge.length() == 0 ? ""
                        : "<span style=\"margin-left:auto;background:" + EcxiTokens.ACCENT + ";color:#fff;"
                                + "border-radius:999px;padding:1px 8px;font-size:10px;font-weight:700\">"
                                + esc(modeBadge) + "</span>")
                + "</div>");
    }

    public static HorizontalPanel kpis() {
        HorizontalPanel p = new HorizontalPanel();
        p.setSpacing(8);
        p.getElement().setAttribute("style", "padding:.7rem 1rem 0 1rem");
        return p;
    }

    public static HTML kpi(String label, String id) {
        return new HTML("<div style=\"min-width:120px;padding:.55rem .8rem;border:1px solid " + EcxiTokens.LINE
                + ";border-radius:10px;background:" + EcxiTokens.CARD + "\">"
                + "<div style=\"color:" + EcxiTokens.MUTED + ";font-size:10px;text-transform:uppercase;"
                + "letter-spacing:.06em\">" + esc(label) + "</div>"
                + "<div id=\"" + esc(id) + "\" style=\"color:" + EcxiTokens.TEXT
                + ";font-size:19px;font-weight:700\">—</div></div>");
    }

    public static HTML sectionTitle(String text) {
        return new HTML("<div style=\"margin:1rem 1rem .35rem 1rem;color:" + EcxiTokens.MUTED
                + ";font-size:11px;text-transform:uppercase;letter-spacing:.08em\">" + esc(text) + "</div>");
    }

    public static Label statusLine() {
        Label l = new Label("loading…");
        l.getElement().setAttribute("style", "padding:.4rem 1rem;color:" + EcxiTokens.MUTED + ";font-size:11px");
        return l;
    }

    public static HTML footer(boolean draftOnly, String mode) {
        return new HTML("<div style=\"margin:1.1rem 1rem 1.2rem;padding-top:.6rem;border-top:1px solid "
                + EcxiTokens.LINE + ";color:" + EcxiTokens.MUTED + ";font-size:11px\">"
                + "<b style=\"color:" + EcxiTokens.ACCENT + "\">" + EcxiTokens.ATTRIBUTION + "</b>"
                + " · read-only console · GET only · draft_only="
                + (draftOnly ? "true" : "false") + " · " + esc(mode) + "</div>");
    }

    public static VerticalPanel root() {
        VerticalPanel v = new VerticalPanel();
        v.setWidth("100%");
        v.getElement().setAttribute("style", "min-height:100vh;background:" + EcxiTokens.BG);
        return v;
    }

    public static String esc(String s) {
        if (s == null) {
            return "";
        }
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }
}
