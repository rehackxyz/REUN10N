/*
 * paperdesk licence checker 1.0
 *
 * The licence key is compared against an obfuscated table. Someone assumed
 * that "not plain text" means "not readable" - this is the challenge.
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define KEY 0x5A
#define FLAG_KEY 0x37

/* marker so the table is easy to find once you are looking at .rodata */
static const char table_id[] = "PDKEYv1";

static const unsigned char licence_enc[] = {
    0x34, 0x6a, 0x2e, 0x69, 0x38, 0x6a, 0x6a, 0x31, 0x05, 0x3b, 0x39, 0x39,
    0x69, 0x29, 0x29,
    0x00
};

static const unsigned char flag_enc[] = {
    0x45, 0x52, 0x54, 0x43, 0x51, 0x05, 0x01, 0x4c, 0x4f, 0x07, 0x45, 0x68,
    0x06, 0x02, 0x68, 0x59, 0x07, 0x43, 0x68, 0x04, 0x59, 0x54, 0x45, 0x4e,
    0x47, 0x43, 0x06, 0x07, 0x59, 0x4a,
    0x00
};

static void decode(const unsigned char *in, unsigned char key, char *out, size_t n)
{
    for (size_t i = 0; i < n; i++) out[i] = (char)(in[i] ^ key);
    out[n] = '\0';
}

int main(void)
{
    char line[128];
    char want[128];
    char flag[128];

    decode(licence_enc, KEY, want, sizeof licence_enc - 1);
    printf("paperdesk licence checker 1.0\nlicence key: ");
    fflush(stdout);
    if (!fgets(line, sizeof line, stdin)) return 1;
    line[strcspn(line, "\r\n")] = '\0';

    if (strcmp(line, want) != 0) {
        printf("invalid licence key\n");
        return 1;
    }
    decode(flag_enc, FLAG_KEY, flag, sizeof flag_enc - 1);
    printf("valid. this copy is registered to: %s\n", flag);
    return 0;
}
