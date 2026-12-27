package com.coldstore.lathe;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView view = new TextView(this);
        view.setPadding(48, 48, 48, 48);
        String key = Vault.open(this);
        view.setText(key.isEmpty() ? "lathe is idle" : "cut: " + key);
        setContentView(view);
    }
}
