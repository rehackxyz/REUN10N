package com.paperdesk.nativechecks;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

/* The check moved to native code "for performance". The constant came along. */
public class MainActivity extends Activity {
    static { System.loadLibrary("papercheck"); }
    private static native String build();
    private static native boolean check(String s);

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView tv = new TextView(this);
        tv.setText("native check loaded: " + check(build()));
        setContentView(tv);
    }
}
