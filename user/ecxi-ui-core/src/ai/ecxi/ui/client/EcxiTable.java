package ai.ecxi.ui.client;

import com.google.gwt.user.client.ui.FlexTable;
import com.google.gwt.user.client.ui.HTML;

/**
 * Table of record for ECXI consoles: uppercase header row, one row per record, state chip column.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 */
public class EcxiTable extends FlexTable {

    public EcxiTable() {
        super();
        setCellSpacing(0);
        setWidth("100%");
        getElement().setAttribute("style", "margin:0 1rem;width:auto;font-size:13px");
        getRowFormatter().addStyleName(0, "ecxi-th");
    }

    public void header(String[] cols) {
        for (int i = 0; i < cols.length; i++) {
            setHTML(0, i, "<span style=\"color:" + EcxiTokens.MUTED + ";font-size:10px;"
                    + "text-transform:uppercase;letter-spacing:.06em\">" + EcxiShell.esc(cols[i]) + "</span>");
        }
    }

    public void clearRows() {
        for (int r = getRowCount() - 1; r >= 1; r--) {
            removeRow(r);
        }
    }

    /** Renders one row; the last cell is treated as a state and rendered as a chip. */
    public void addRow(String[] cells) {
        int r = getRowCount();
        for (int c = 0; c < cells.length; c++) {
            String v = cells[c] == null ? "" : cells[c];
            if (c == cells.length - 1) {
                setWidget(r, c, new HTML(chip(v)));
            } else {
                setHTML(r, c, "<span style=\"color:" + EcxiTokens.TEXT + "\">" + EcxiShell.esc(v) + "</span>");
            }
            getCellFormatter().getElement(r, c)
                    .setAttribute("style", "padding:6px 8px;border-bottom:1px solid " + EcxiTokens.LINE);
        }
    }

    public int bodyRows() {
        return Math.max(0, getRowCount() - 1);
    }

    private static String chip(String state) {
        String s = state == null ? "" : state.toUpperCase();
        String color = EcxiTokens.MUTED;
        if (s.contains("LIVE") || s.contains("OK") || s.contains("GREEN")) {
            color = EcxiTokens.OK;
        } else if (s.contains("DRAFT") || s.contains("HITL") || s.contains("WARN")) {
            color = EcxiTokens.WARN;
        } else if (s.contains("DOWN") || s.contains("RED") || s.contains("REFUSED")) {
            color = EcxiTokens.BAD;
        }
        return "<span style=\"border:1px solid " + color + ";color:" + color + ";border-radius:999px;"
                + "padding:1px 7px;font-size:10px;font-weight:700\">" + EcxiShell.esc(state) + "</span>";
    }
}
