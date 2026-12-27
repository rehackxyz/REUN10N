package com.keystone.notes;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setPadding(48, 48, 48, 48);

        TextView label = new TextView(this);
        label.setText(R.string.hint);
        EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_TEXT);
        Button go = new Button(this);
        go.setText("Unlock");
        go.setOnClickListener(v -> {
            if (Vault.unlock(input.getText().toString())) {
                Toast.makeText(this, "vault open", Toast.LENGTH_LONG).show();
            } else {
                Toast.makeText(this, "wrong key", Toast.LENGTH_SHORT).show();
            }
        });

        box.addView(label);
        box.addView(input);
        box.addView(go);
        setContentView(box);
    }
}
