/*
 * paperdesk greeting 0.1 — prints whatever you type, which is the whole bug.
 */
#include <stdio.h>
#include <string.h>

/* the flag is read into a global: fixed address, because there is no PIE */
char flagbuf[128];

static void load_flag(void)
{
    FILE *f = fopen("/flag", "r");
    if (!f) return;
    if (fgets(flagbuf, sizeof flagbuf, f)) {
        flagbuf[strcspn(flagbuf, "\r\n")] = '\0';
    }
    fclose(f);
}

int main(void)
{
    char buf[64];
    setvbuf(stdout, NULL, _IONBF, 0);
    load_flag();
    puts("paperdesk greeting service — say hello:");
    while (fgets(buf, sizeof buf, stdin)) {
        printf("hello, ");
        printf(buf);              /* <- user input as the format string */
        puts("");
    }
    return 0;
}
