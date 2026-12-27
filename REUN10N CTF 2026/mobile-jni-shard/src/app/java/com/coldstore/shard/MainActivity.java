package com.coldstore.shard;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setPadding(48, 48, 48, 48);

        TextView status = new TextView(this);
        status.setText("shard key:");
        EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT);
        Button go = new Button(this);
        go.setText("Check");
        go.setOnClickListener(v -> {
            int r = Vault.nativeCheck(input.getText().toString());
            status.setText(r == -1 ? "shard open" : "mismatch at " + r);
        });

        box.addView(status);
        box.addView(input);
        box.addView(go);
        setContentView(box);
    }
}
