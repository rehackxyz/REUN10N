/*
 * Call a JNI export without a JVM.
 *
 * The library only touches two slots of the JNIEnv function table: 169
 * GetStringUTFChars and 170 ReleaseStringUTFChars. Fill those in by hand, pass
 * a pointer to our own table as the JNIEnv, and treat the jstring argument as
 * the raw C string it will be handed back as.
 *
 * usage: jniharness <lib.so> <Java_..._nativeCheck> < candidates
 */
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

typedef int (*jni_entry)(void *env, void *cls, void *jstr);
static void *fn_table[256];

static void *fake_get(void *env, void *str, unsigned char *iscopy)
{
    (void) env;
    if (iscopy) *iscopy = 0;
    return str;
}

static void fake_release(void *env, void *str, const char *chars)
{
    (void) env; (void) str; (void) chars;
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "usage: jniharness <lib.so> <symbol> < candidates\n");
        return 2;
    }
    void *h = dlopen(argv[1], RTLD_NOW);
    if (!h) { fprintf(stderr, "dlopen: %s\n", dlerror()); return 2; }
    jni_entry call = (jni_entry) dlsym(h, argv[2]);
    if (!call) { fprintf(stderr, "dlsym: %s\n", dlerror()); return 2; }

    fn_table[169] = (void *) fake_get;
    fn_table[170] = (void *) fake_release;

    /* JNIEnv is a pointer to (a pointer to) the function table */
    void **env = &fn_table[0];

    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = '\0';
        printf("%d\n", call((void *) &env, (void *) 0, (void *) line));
        fflush(stdout);
    }
    return 0;
}
