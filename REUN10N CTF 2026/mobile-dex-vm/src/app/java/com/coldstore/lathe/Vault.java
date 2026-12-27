package com.coldstore.lathe;

import android.content.Context;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

/** Loads the lathe program and lets it cut the key out of its own constants. */
final class Vault {
    private static final String PAD = "field-vm-3.0";

    static String open(Context ctx) {
        try {
            InputStream in = ctx.getAssets().open("program.bin");
            ByteArrayOutputStream buf = new ByteArrayOutputStream();
            byte[] chunk = new byte[4096];
            int got;
            while ((got = in.read(chunk)) > 0) {
                buf.write(chunk, 0, got);
            }
            in.close();
            byte[] raw = buf.toByteArray();
            for (int i = 0; i < raw.length; i++) {
                raw[i] = (byte) (raw[i] ^ PAD.charAt(i % PAD.length()));
            }
            byte[] out = Vm.run(raw);
            return out == null ? "" : new String(out, StandardCharsets.UTF_8);
        } catch (Exception e) {
            return "";
        }
    }
}
