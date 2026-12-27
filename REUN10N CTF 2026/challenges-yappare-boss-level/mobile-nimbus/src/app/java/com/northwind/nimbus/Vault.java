package com.northwind.nimbus;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;

import java.io.File;
import java.io.FileOutputStream;

public class Vault {

    static String recovery() {
        byte[] b = Base64.decode(VaultData.BLOB, Base64.DEFAULT);
        for (int i = 0; i < b.length; i++) {
            b[i] = (byte) (b[i] ^ (0x23 + i * 5));
        }
        return new String(b);
    }

    static void ensure(Context ctx) {
        try {
            // The recovery code lives in the app's private preferences.
            SharedPreferences sp = ctx.getSharedPreferences("nimbus_prefs", Context.MODE_PRIVATE);
            if (!sp.contains("recovery")) {
                sp.edit().putString("recovery", recovery()).commit();
            }

            File dir = new File(ctx.getFilesDir(), "vault");
            if (!dir.exists()) dir.mkdirs();

            File n = new File(dir, "notes.txt");
            if (!n.exists()) {
                FileOutputStream os = new FileOutputStream(n);
                os.write("Q3 sync OK; pending invoice review.\n".getBytes());
                os.close();
            }

            File r = new File(dir, "recovery.txt");
            if (!r.exists()) {
                FileOutputStream os = new FileOutputStream(r);
                os.write("recovery code rotated - kept in app preferences (nimbus_prefs)\n".getBytes());
                os.close();
            }
        } catch (Exception e) {
            // ignore
        }
    }
}
