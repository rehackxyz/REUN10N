package com.coldstore.field;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView view = new TextView(this);
        view.setPadding(48, 48, 48, 48);
        String note = VaultStore.note(this);
        view.setText(note.isEmpty() ? "no field note synced yet" : "note: " + note);
        setContentView(view);
    }
}
