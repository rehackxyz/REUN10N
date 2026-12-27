package com.coldstore.veil;

final class Vault {
    static {
        System.loadLibrary("veil");
    }

    static native int nativeCheck(String candidate);

    static boolean unlock(String candidate) {
        return nativeCheck(candidate) == -1;
    }
}
