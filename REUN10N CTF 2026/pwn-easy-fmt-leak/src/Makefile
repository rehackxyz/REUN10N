CC     ?= gcc
CFLAGS ?= -O0 -fno-stack-protector -no-pie -fno-pie -m64
TARGET := fmt
all: $(TARGET)
$(TARGET): fmt.c
	$(CC) $(CFLAGS) -o $@ $<
clean:
	rm -f $(TARGET)
