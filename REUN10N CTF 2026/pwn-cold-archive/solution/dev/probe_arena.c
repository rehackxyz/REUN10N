/* Ground truth for the unsorted-bin leak offset. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

int main(void)
{
    void *a = malloc(0x4F0);
    void *q = malloc(0x20);
    void *g = malloc(0x4F0);
    void *h = malloc(0x20);
    memset(a, 'A', 0x4F0);
    free(a);
    free(g);
    uint64_t fd = *(uint64_t *) a;              /* &main_arena.bins[0] */
    uint64_t bk = *(uint64_t *) ((char *) a + 8);
    uint64_t libc = (uint64_t) &system - 0x50D00;
    printf("system      = %p\n", (void *) &system);
    printf("libc base   = %#lx\n", libc);
    printf("unsorted fd = %#lx  -> offset %#lx\n", fd, fd - libc);
    printf("unsorted bk = %#lx  (heap)\n", bk);
    printf("heap base   = %#lx\n", (uint64_t) a - 0x10);
    printf("A->bk - A   = %#lx\n", bk - ((uint64_t) a - 0x10));
    return 0;
}
