package com.northwind.nimbus;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;

public class ShareActivity extends Activity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        WebView wv = new WebView(this);
        WebSettings s = wv.getSettings();
        s.setJavaScriptEnabled(true);
        wv.addJavascriptInterface(new Bridge(), "nimbus");
        setContentView(wv);

        String url = getIntent().getStringExtra("url");
        if (url != null) {
            wv.loadUrl(url);
        }
    }

    public class Bridge {
        @JavascriptInterface
        public void open(String uri) {
            try {
                Intent i = Intent.parseUri(uri, Intent.URI_INTENT_SCHEME);
                startActivity(i);
            } catch (Exception e) {
                // ignore
            }
        }
    }
}
