/*
 * libveil — obfuscated shard check. The comparison table is stored encrypted
 * and the keystream is derived at runtime from a small seed, so the bytes in
 * .rodata are not the bytes that matter.
 */
typedef int jint;

#define N 35

static const unsigned char SEED[6] = {
    0x5d, 0xa3, 0x17, 0xe9, 0x3b, 0x74
};
static const unsigned char ENC[35] = {
    0x06, 0xc8, 0x15, 0x02, 0x84, 0x76, 0x32, 0x7e, 0x04, 0x1e, 0xd0, 0x07,
    0x88, 0x32, 0x6d, 0x06, 0x4b, 0xc4, 0x55, 0x24, 0xe9, 0x18, 0xc0, 0xc6,
    0x8a, 0x7f, 0x3e, 0x4c, 0xaa, 0x01, 0x6d, 0x26, 0xba, 0x76, 0x39
};


static unsigned char ks(unsigned int i)
{
    unsigned int x = (unsigned int)SEED[i % 6] ^ (i * 37u + 11u);
    x ^= (x >> 3);
    return (unsigned char)(x & 0xffu);
}

static unsigned char rol8(unsigned char v, unsigned int k)
{
    return (unsigned char)((v << k) | (v >> (8 - k)));
}

/* static: nothing outside this object can call it */
static int core(const char *s)
{
    unsigned int pc = 0, i = 0, spin = 0;
    unsigned char acc = 0;
    for (;;) {
        switch (pc) {
        case 0:  i = 0;            pc = 1;  break;
        case 1:  pc = (i >= N) ? 9u : 2u; break;
        case 2:  acc = (unsigned char)(s[i] ^ ks(i)); pc = 3; break;
        case 3:  acc = rol8(acc, (i % 5u) + 1u);       pc = 4; break;
        case 4:  acc ^= (unsigned char)(0x5a + i);
                 pc = (acc != ENC[i]) ? 8u : 5u;      break;
        case 5:  i = i + 1u;       pc = 6;  break;
        case 6:  spin ^= (i << 2) | 1u; pc = ((spin & 1u) == (i & 1u)) ? 1u : 7u; break;
        case 7:  pc = 1;           break;
        case 8:  return (int)i;
        default: return -1;
        }
    }
}

/* 169 GetStringUTFChars, 170 ReleaseStringUTFChars */
__attribute__((visibility("default")))
jint Java_com_coldstore_veil_Vault_nativeCheck(void *env, void *cls, void *jstr)
{
    (void)cls;
    void **tbl = *(void ***)env;
    const char *(*get)(void *, void *, unsigned char *) = (void *)tbl[169];
    void (*rel)(void *, void *, const char *) = (void *)tbl[170];
    const char *s = get(env, jstr, (unsigned char *)0);
    jint r = core(s);
    rel(env, jstr, s);
    return r;
}
