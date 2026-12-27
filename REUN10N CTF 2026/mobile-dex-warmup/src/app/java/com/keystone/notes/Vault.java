package com.keystone.notes;

import android.util.Base64;

/** Turns the on-disk tape back into the vault key. */
final class Vault {
    private static final String TAPE =
            "XXEXML74rGxiQkwo89mNOzdXW7B7AnXltNr8njN9G8+6q+bRVrWLQ0o=";
    private static final String SCHED = "2f137a51c4e9b026";

    private static int[] sched() {
        int[] out = new int[SCHED.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = Integer.parseInt(SCHED.substring(i * 2, i * 2 + 2), 16);
        }
        return out;
    }

    static String open() {
        byte[] tape = Base64.decode(TAPE, Base64.NO_WRAP);
        int[] s = sched();
        byte[] out = new byte[tape.length];
        for (int i = 0; i < tape.length; i++) {
            int k = (s[i % s.length] ^ (i * 7)) & 0xff;
            out[i] = (byte) (tape[i] ^ k);
        }
        return new String(out);
    }

    static boolean unlock(String candidate) {
        return open().equals(candidate);
    }
}
