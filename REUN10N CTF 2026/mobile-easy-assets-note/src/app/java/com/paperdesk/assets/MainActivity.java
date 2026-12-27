package com.paperdesk.assets;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

/* paperdesk field notes: the reader just shows a bundled note. */
public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView tv = new TextView(this);
        tv.setText("read the bundled field note");
        setContentView(tv);
    }
}
