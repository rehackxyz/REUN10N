CC      ?= gcc
CFLAGS  ?= -O0 -fno-stack-protector -no-pie -fno-pie -m64
TARGET  := ret2win

all: $(TARGET)

$(TARGET): ret2win.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f $(TARGET)
