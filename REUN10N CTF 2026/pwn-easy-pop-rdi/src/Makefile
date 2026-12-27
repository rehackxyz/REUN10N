CC     ?= gcc
CFLAGS ?= -O0 -fno-stack-protector -no-pie -fno-pie -m64
TARGET := poprdi
all: $(TARGET)
$(TARGET): poprdi.c
	$(CC) $(CFLAGS) -o $@ $<
clean:
	rm -f $(TARGET)
