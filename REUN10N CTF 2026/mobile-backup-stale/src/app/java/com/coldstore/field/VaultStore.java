package com.coldstore.field;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

import javax.crypto.Cipher;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** Unwraps the field note that the sync service drops into shared prefs. */
final class VaultStore {
    /** pinned per deployment; the sync service uses the same one */
    static final String PHRASE = "field-notes-2026-coldstore";

    static byte[] unwrap(String saltHex, String blobB64) throws Exception {
        byte[] salt = hex(saltHex);
        byte[] blob = Base64.decode(blobB64, Base64.NO_WRAP);
        byte[] iv = new byte[16];
        byte[] ct = new byte[blob.length - 16];
        System.arraycopy(blob, 0, iv, 0, 16);
        System.arraycopy(blob, 16, ct, 0, ct.length);

        MessageDigest md = MessageDigest.getInstance("SHA-256");
        md.update(salt);
        byte[] key = md.digest(PHRASE.getBytes(StandardCharsets.UTF_8));

        Cipher c = Cipher.getInstance("AES/CBC/PKCS5Padding");
        c.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"), new IvParameterSpec(iv));
        return c.doFinal(ct);
    }

    static String note(Context ctx) {
        SharedPreferences sp = ctx.getSharedPreferences("field", Context.MODE_PRIVATE);
        try {
            return new String(unwrap(sp.getString("vault_salt", ""),
                                     sp.getString("vault_blob", "")),
                              StandardCharsets.UTF_8);
        } catch (Exception e) {
            return "";
        }
    }

    private static byte[] hex(String s) {
        byte[] out = new byte[s.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = (byte) Integer.parseInt(s.substring(i * 2, i * 2 + 2), 16);
        }
        return out;
    }
}
