/* paperdesk licence check, native "for performance" */
#include <string.h>
#include <jni.h>

#define KEY 0x5A

/* marker, then the licence blob XORed with KEY; one array so the layout is
 * exactly what it looks like */
__attribute__((used)) static const unsigned char blob[] = {
    0x50, 0x44, 0x4e, 0x41, 0x54, 0x49, 0x56, 0x45, 0x31, 0x00,
    0x28, 0x3f, 0x39, 0x2e, 0x3c, 0x68, 0x6c, 0x21, 0x34, 0x6e, 0x2e, 0x6b, 0x2c, 0x69, 0x05, 0x36, 0x6b, 0x38, 0x6f, 0x05, 0x2e, 0x28, 0x6e, 0x2c, 0x69, 0x36, 0x05, 0x2d, 0x6b, 0x2e, 0x32, 0x05, 0x2e, 0x32, 0x69, 0x05, 0x6e, 0x2a, 0x31, 0x27,
    0x00
};

static const unsigned char *licence_enc(void)
{
    return blob + sizeof("PDNATIVE1");
}

static void decode(char *out, size_t n)
{
    const unsigned char *src = licence_enc();
    size_t i;
    for (i = 0; i < n; i++) out[i] = (char)(src[i] ^ KEY);
    out[n] = '\0';
}

JNIEXPORT jstring JNICALL
Java_com_paperdesk_nativechecks_MainActivity_build(JNIEnv *env, jclass cls)
{
    char buf[128];
    decode(buf, 40 /* strlen of the decoded licence */);
    return (*env)->NewStringUTF(env, buf);
}

JNIEXPORT jboolean JNICALL
Java_com_paperdesk_nativechecks_MainActivity_check(JNIEnv *env, jclass cls, jstring s)
{
    char want[128];
    const char *got = (*env)->GetStringUTFChars(env, s, 0);
    jboolean ok;
    decode(want, 40 /* strlen of the decoded licence */);
    ok = (jboolean) (strcmp(got, want) == 0);
    (*env)->ReleaseStringUTFChars(env, s, got);
    return ok;
}
