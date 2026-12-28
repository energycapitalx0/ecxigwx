package ai.ecxi.ui.client;

import com.google.gwt.http.client.Request;
import com.google.gwt.http.client.RequestBuilder;
import com.google.gwt.http.client.RequestCallback;
import com.google.gwt.http.client.RequestException;
import com.google.gwt.http.client.Response;
import com.google.gwt.json.client.JSONParser;
import com.google.gwt.json.client.JSONValue;

/**
 * GET-only JSON transport for ECXI consoles.
 *
 * POWERED BY ECXI · MANAGED BY ENERGY CAPITAL LLC
 *
 * Estate law: UI consoles are read-only clients. There is deliberately no post()/put()/delete()
 * here — mutations are HITL actions in the owning service, never in a browser console.
 */
public final class EcxiGet {

    /** Callback surface: exactly one of the two methods fires. */
    public interface Handler {
        void onJson(JSONValue value);

        void onError(String message);
    }

    private EcxiGet() {
    }

    public static void json(final String url, final Handler handler) {
        RequestBuilder rb = new RequestBuilder(RequestBuilder.GET, url);
        rb.setHeader("accept", "application/json");
        rb.setTimeoutMillis(8000);
        try {
            rb.sendRequest(null, new RequestCallback() {
                public void onResponseReceived(Request request, Response response) {
                    int code = response.getStatusCode();
                    if (code != 200) {
                        handler.onError("HTTP " + code + " · " + url);
                        return;
                    }
                    try {
                        handler.onJson(JSONParser.parseStrict(response.getText()));
                    } catch (RuntimeException e) {
                        handler.onError("bad JSON from " + url + ": " + e.getMessage());
                    }
                }

                public void onError(Request request, Throwable e) {
                    handler.onError("transport error · " + url + " · " + e.getMessage());
                }
            });
        } catch (RequestException e) {
            handler.onError("request refused · " + url + " · " + e.getMessage());
        }
    }
}
