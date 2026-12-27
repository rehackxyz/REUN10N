/*
 * paperdesk note taker 0.1 — the first thing anyone writes, and the reason
 * "don't use gets()" is still on every checklist.
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

__attribute__((used)) void win(void)
{
    FILE *f = fopen("/flag", "r");
    char buf[128];
    if (!f) { puts("no flag mounted"); return; }
    while (fgets(buf, sizeof buf, f)) fputs(buf, stdout);
    fclose(f);
    fflush(stdout);
    exit(0);
}

void note(void)
{
    char buf[64];
    puts("note (max 64 chars):");
    fflush(stdout);
    /* reads up to 200 bytes into a 64-byte buffer: the whole challenge */
    if (read(0, buf, 200) < 0) { perror("read"); exit(1); }
    printf("saved: %s\n", buf);
    fflush(stdout);
}

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("paperdesk note taker 0.1");
    note();
    puts("bye");
    return 0;
}
