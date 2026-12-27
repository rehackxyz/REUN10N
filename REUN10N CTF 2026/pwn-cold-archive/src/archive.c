/*
 * coldarchive — the vault appliance's ingest daemon.
 *
 * Operators push blobs into the archive, inspect them, amend them and purge
 * them. Blobs are capped at 0x500 bytes because the appliance is memory
 * constrained; the daemon keeps at most 16 of them.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_BLOBS 16
#define MAX_SIZE  0x500

struct blob {
    unsigned char *data;
    size_t len;
    int state; /* 0 = empty, 1 = live, 2 = purged */
};

static struct blob archive[MAX_BLOBS];

static void flush_in(void) { int c; while ((c = getchar()) != '\n' && c != EOF) {} }

static unsigned long read_num(const char *prompt)
{
    char buf[32];
    printf("%s", prompt);
    fflush(stdout);
    if (!fgets(buf, sizeof buf, stdin))
        exit(0);
    return strtoul(buf, NULL, 0);
}

static int pick_slot(void)
{
    unsigned long i = read_num("slot> ");
    if (i >= MAX_BLOBS) {
        puts("no such slot");
        return -1;
    }
    return (int)i;
}

static void do_ingest(void)
{
    int i;
    for (i = 0; i < MAX_BLOBS; i++)
        if (archive[i].state == 0)
            break;
    if (i == MAX_BLOBS) {
        puts("archive full");
        return;
    }

    unsigned long n = read_num("size> ");
    if (n == 0 || n > MAX_SIZE) {
        puts("size out of range");
        return;
    }

    archive[i].data = malloc(n);
    if (!archive[i].data) {
        puts("no memory");
        return;
    }
    archive[i].len = n;
    archive[i].state = 1;

    printf("data> ");
    fflush(stdout);
    size_t got = fread(archive[i].data, 1, n, stdin);
    if (got < n && feof(stdin))
        exit(0);
    flush_in();
}

static void do_inspect(void)
{
    int i = pick_slot();
    if (i < 0 || archive[i].state == 0) {
        puts("slot empty");
        return;
    }
    printf("blob[%d] (%zu bytes):\n", i, archive[i].len);
    fflush(stdout);
    write(1, archive[i].data, archive[i].len);
    putchar('\n');
    fflush(stdout);
}

static void do_amend(void)
{
    int i = pick_slot();
    if (i < 0 || archive[i].state == 0) {
        puts("slot empty");
        return;
    }
    printf("data> ");
    fflush(stdout);
    size_t got = fread(archive[i].data, 1, archive[i].len, stdin);
    if (got < archive[i].len && feof(stdin))
        exit(0);
    flush_in();
    puts("amended");
}

static void do_purge(void)
{
    int i = pick_slot();
    if (i < 0 || archive[i].state == 0) {
        puts("slot empty");
        return;
    }
    /* The purge is deferred: the appliance reclaims the arena lazily so that
       in-flight readers keep a stable view. */
    free(archive[i].data);
    archive[i].state = 2;
    puts("purged");
}

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stdin, NULL, _IONBF, 0);

    puts("coldarchive ingest daemon 2.4.1");
    puts("vault appliance / operator console");

    for (;;) {
        puts("");
        puts("1) ingest  2) inspect  3) amend  4) purge  5) quit");
        unsigned long choice = read_num("> ");
        switch (choice) {
        case 1: do_ingest();  break;
        case 2: do_inspect(); break;
        case 3: do_amend();   break;
        case 4: do_purge();   break;
        case 5: puts("bye"); return 0;
        default: puts("unknown command");
        }
    }
}
