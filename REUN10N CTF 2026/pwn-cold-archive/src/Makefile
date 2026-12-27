CC      ?= gcc
CFLAGS  ?= -O2 -fstack-protector-strong -fPIE -D_FORTIFY_SOURCE=2 -Wall
LDFLAGS ?= -pie -Wl,-z,relro,-z,now

all: archive

archive: archive.c
	$(CC) $(CFLAGS) -o archive archive.c $(LDFLAGS)

clean:
	rm -f archive

.PHONY: all clean
