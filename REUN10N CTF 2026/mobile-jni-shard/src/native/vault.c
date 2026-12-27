/*
 * libshard — native half of the Coldstore shard key check.
 * Built for arm64-v8a, no libc: the JNI entry only touches the JNIEnv table.
 */
typedef int jint;

#define VAULT_LEN 39

static const unsigned char K[8] = {0x3f, 0x91, 0x5c, 0x24, 0xe7, 0x0b, 0x6a, 0xd2};

/* every byte of the key, pre-rotated */
static const unsigned char TAB[VAULT_LEN] = {
    0x9a, 0xd3, 0xf9, 0x05, 0x30, 0x72, 0x71, 0x4d, 0xb0, 0xff, 0x70, 0x59,
    0xbe, 0xa3, 0xc1, 0x1b, 0x45, 0x2d, 0x82, 0xa2, 0x23, 0xe0, 0xa9, 0x3e,
    0x89, 0x9d, 0xbc, 0x82, 0x6d, 0xec, 0x0c, 0x36, 0x8a, 0x5a, 0x05, 0x2a,
    0x46, 0xc1, 0x71,
};

static unsigned char rol8(unsigned char v, unsigned int k)
{
    return (unsigned char)((v << k) | (v >> (8 - k)));
}

__attribute__((visibility("default")))
int vault_check(const char *s)
{
    int i;
    for (i = 0; i < VAULT_LEN; i++) {
        unsigned char c = (unsigned char)s[i];
        if (s[i] == 0) return i;
        if (rol8((unsigned char)(c ^ K[i & 7]), (unsigned int)((i % 5) + 1)) != TAB[i])
            return i;
    }
    return -1;
}

/* JNIEnv indices: 169 GetStringUTFChars, 170 ReleaseStringUTFChars */
__attribute__((visibility("default")))
jint Java_com_coldstore_shard_Vault_nativeCheck(void *env, void *cls, void *jstr)
{
    void **tbl = *(void ***)env;
    const char *(*get)(void *, void *, unsigned char *) = (void *)tbl[169];
    void (*rel)(void *, void *, const char *) = (void *)tbl[170];
    const char *s = get(env, jstr, (unsigned char *)0);
    jint r = vault_check(s);
    rel(env, jstr, s);
    return r;
}
