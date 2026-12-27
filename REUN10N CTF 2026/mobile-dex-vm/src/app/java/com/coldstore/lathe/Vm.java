package com.coldstore.lathe;

/**
 * The lathe: a tiny stack machine. Blob layout is
 *   [codeLen hi][codeLen lo][code...][const pool...]
 * and the const pool is addressed by the single register R.
 */
final class Vm {
    static final int PUSH  = 0x71;
    static final int LOADI = 0x5c;
    static final int INCR  = 0x7e;
    static final int LOADR = 0x4a;
    static final int LOADN = 0x33;
    static final int XOR   = 0x22;
    static final int ADD   = 0x3c;
    static final int ROL1  = 0x04;
    static final int EMIT  = 0x9d;
    static final int JNZ   = 0x5e;
    static final int HALT  = 0x00;

    static byte[] run(byte[] blob) {
        int codeLen = ((blob[0] & 0xff) << 8) | (blob[1] & 0xff);
        int pool = 2 + codeLen;
        int[] st = new int[64];
        byte[] out = new byte[blob.length];
        int sp = 0, r = 0, pc = 2, n = 0;
        while (true) {
            int op = blob[pc++] & 0xff;
            switch (op) {
                case PUSH:  st[sp++] = blob[pc++] & 0xff; break;
                case LOADI: r = blob[pc++] & 0xff; break;
                case INCR:  r = (r + 1) & 0xff; break;
                case LOADR: st[sp++] = r; break;
                case LOADN: st[sp++] = blob[pool + r] & 0xff; break;
                case XOR:   sp--; st[sp - 1] = (st[sp - 1] ^ st[sp]) & 0xff; break;
                case ADD:   sp--; st[sp - 1] = (st[sp - 1] + st[sp]) & 0xff; break;
                case ROL1:  st[sp - 1] = ((st[sp - 1] << 1) | (st[sp - 1] >> 7)) & 0xff; break;
                case EMIT:  out[n++] = (byte) st[--sp]; break;
                case JNZ:   pc = (st[--sp] != 0) ? (blob[pc] & 0xff) : pc + 1; break;
                case HALT:  return java.util.Arrays.copyOf(out, n);
                default:    return null;
            }
        }
    }
}
