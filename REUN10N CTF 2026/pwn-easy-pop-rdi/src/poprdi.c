/*
 * paperdesk authoriser 0.1 — the flag printer is gated on an argument, which
 * is what separates "jump to win" from "call win properly".
 */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

/*
 * One gadget, in the binary, on purpose: this challenge is about where the
 * first argument comes from (rdi), not about hunting gadgets in libc.
 */
__asm__(
    ".text\n"
    ".globl pop_rdi_ret\n"
    ".type pop_rdi_ret, @function\n"
    "pop_rdi_ret:\n"
    "    pop %rdi\n"
    "    ret\n"
);

__attribute__((used)) void win(unsigned long ticket)
{
    if (ticket != 0xdeadbeefcafeUL) {
        puts("ticket rejected");
        return;
    }
    FILE *f = fopen("/flag", "r");
    char buf[128];
    if (!f) { puts("no flag mounted"); exit(0); }
    while (fgets(buf, sizeof buf, f)) fputs(buf, stdout);
    fclose(f);
    fflush(stdout);
    exit(0);
}

int main(void)
{
    char buf[64];
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("paperdesk authoriser — present your ticket:");
    if (read(0, buf, 200) < 0) { perror("read"); return 1; }
    puts("ticket recorded");
    return 0;
}
