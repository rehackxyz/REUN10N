/* Not part of the challenge build: prints the libio layout we need. */
#include <stdio.h>
#include <stddef.h>

#include <stdio.h>

int main(void)
{
#define P(f) printf("%-22s %#04zx\n", #f, offsetof(struct _IO_FILE, f))
    P(_flags);
    P(_IO_read_ptr);
    P(_IO_read_base);
    P(_IO_write_base);
    P(_IO_write_ptr);
    P(_IO_write_end);
    P(_IO_buf_base);
    P(_IO_buf_end);
    P(_chain);
    P(_fileno);
    P(_lock);
    P(_offset);
    P(_codecvt);
    P(_wide_data);
    P(_mode);
    P(_unused2);
#undef P

    printf("\n_IO_wide_data is opaque in modern headers; using offsets from the\n"
           "binary via the codecvt/vtable layout below.\n");

    printf("vtable (inferred, sizeof-8) %#04zx\n", sizeof(struct _IO_FILE) - 8);
    printf("sizeof(struct _IO_FILE)=%#zx\n", sizeof(struct _IO_FILE));
    return 0;
}
