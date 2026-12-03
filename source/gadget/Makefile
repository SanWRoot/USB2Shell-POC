CC ?= gcc
CFLAGS ?= -O2 -Wall -Wextra -std=gnu11
SRC = usb2shell_gadget.c scsi.c main.c
BIN = usb2shell_gadget

all: $(BIN)

$(BIN): $(SRC)
	$(CC) $(CFLAGS) -o $@ $(SRC)

clean:
	rm -f $(BIN)

.PHONY: all clean