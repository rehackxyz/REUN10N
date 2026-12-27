package com.coldstore.shard;

/** The shard key check lives in the native library. */
final class Vault {
    static {
        System.loadLibrary("shard");
    }

    static native int nativeCheck(String candidate);

    /** -1 means the candidate is the shard key. */
    static boolean unlock(String candidate) {
        return nativeCheck(candidate) == -1;
    }
}
