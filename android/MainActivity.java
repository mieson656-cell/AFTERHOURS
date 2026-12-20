package cell.mieson656.afterhours;

import android.app.Activity;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.WindowInsets;
import android.webkit.*;
import java.io.IOException;
import java.util.Collections;

public final class MainActivity extends Activity {
    private static final String ORIGIN = "https://appassets.androidplatform.net/";
    private static final String START = ORIGIN + "index.html";
    private WebView web;

    private static boolean isPage(Uri url) {
        return START.equals(url.buildUpon().fragment(null).build().toString());
    }

    private final class LocalClient extends WebViewClient {
        @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
            return !req.isForMainFrame() || !isPage(req.getUrl());
        }

        @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
            String url = req.getUrl().buildUpon().fragment(null).build().toString();
            if ("GET".equals(req.getMethod()) && url.startsWith(ORIGIN)) {
                String file = url.substring(ORIGIN.length());
                String type = null;
                if (file.equals("index.html")) type = "text/html";
                if (file.equals("manifest.webmanifest")) type = "application/manifest+json";
                if (file.equals("icon.svg") || file.matches("wallpapers/0[1-8]\\.svg"))
                    type = "image/svg+xml";
                if (type != null) {
                    try {
                        return new WebResourceResponse(type, "UTF-8", 200, "OK",
                            Collections.singletonMap("Cache-Control", "no-store"), getAssets().open(file));
                    } catch (IOException ignored) {
                        // Missing assets also fail closed.
                    }
                }
            }
            return new WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", null, null);
        }
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        web.setBackgroundColor(0xff07111f);
        WebSettings settings = web.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        web.setWebViewClient(new LocalClient());
        if (Build.VERSION.SDK_INT >= 35) {
            web.setOnApplyWindowInsetsListener((v, insets) -> {
                Insets bars = insets.getInsets(WindowInsets.Type.systemBars()
                    | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom);
                return WindowInsets.CONSUMED;
            });
        }
        setContentView(web);
        String fragment = state == null ? null : state.getString("section");
        web.loadUrl(START + (fragment != null && fragment.matches("[a-z]+") ? "#" + fragment : ""));
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        String url = web.getUrl();
        if (url != null) state.putString("section", Uri.parse(url).getFragment());
    }

    @Override public void onBackPressed() {
        String url = web.getUrl();
        String section = url == null ? null : Uri.parse(url).getFragment();
        if (section == null || section.equals("home")) finish();
        else web.evaluateJavascript("location.replace('#home')", null);
    }

    @Override protected void onDestroy() {
        ((android.view.ViewGroup) web.getParent()).removeView(web);
        web.destroy();
        super.onDestroy();
    }
}
