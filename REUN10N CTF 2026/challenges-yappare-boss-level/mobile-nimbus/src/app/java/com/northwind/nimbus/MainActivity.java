package com.northwind.nimbus;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Vault.ensure(this);
        TextView tv = new TextView(this);
        tv.setPadding(48, 48, 48, 48);
        tv.setText("Nimbus is synced.\nVault ready.");
        setContentView(tv);
    }
}
