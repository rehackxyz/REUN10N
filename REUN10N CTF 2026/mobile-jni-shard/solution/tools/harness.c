/*
 * A stand-in for the app's JVM: load the shard library, call the exported
 * check once per stdin line, print the return value. Built for arm64 so it can
 * run under qemu-user - no device, no AVD.
 */
#include <dlfcn.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (argc < 2) {
        fprintf(stderr, "usage: harness <lib.so> < candidates\n");
        return 2;
    }
    void *h = dlopen(argv[1], RTLD_NOW);
    if (!h) {
        fprintf(stderr, "dlopen: %s\n", dlerror());
        return 2;
    }
    int (*check)(const char *) = (int (*)(const char *)) dlsym(h, "vault_check");
    if (!check) {
        fprintf(stderr, "dlsym: %s\n", dlerror());
        return 2;
    }
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = '\0';
        printf("%d\n", check(line));
        fflush(stdout);
    }
    return 0;
}
