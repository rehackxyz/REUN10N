package com.paperdesk.dexstrings;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

/* The licence ships as numbered fragments and is joined at runtime, so no
 * single string in the DEX is the whole answer. The fragments are still all
 * in the string table, and the numbers say how to order them. */
public class MainActivity extends Activity {

    private static final String[] PARTS = {
        "PD2:thr33",
        "PD1:rectf26{",
        "PD3:_p13c3s}",
    };

    private static String licence() {
        StringBuilder sb = new StringBuilder();
        for (int n = 1; n <= PARTS.length; n++) {
            for (String part : PARTS) {
                if (part.startsWith("PD" + n + ":")) {
                    sb.append(part.substring(4));
                }
            }
        }
        return sb.toString();
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView tv = new TextView(this);
        tv.setText("licence: " + licence());
        setContentView(tv);
    }
}
