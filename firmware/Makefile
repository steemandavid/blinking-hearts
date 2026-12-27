# make deps   fetch ch32fun (once)
# make        build blinking-heart.bin
# make flash  write it over USB (heart in boot loader mode, see ../README.md)
# make test   run the behaviour test on the PC
CH32FUN_COMMIT := b199fa5163743c5fdc7105207fcb2e3ec694a434
CH32FUN := ch32fun/ch32fun
PREFIX ?= $(HOME)/.platformio/packages/toolchain-riscv/bin/riscv-wch-elf
TARGET := blinking-heart
TARGET_MCU := CH572
TARGET_MCU_PACKAGE := CH572D
all: $(TARGET).bin
ifneq ($(wildcard $(CH32FUN)/ch32fun.mk),)
include $(CH32FUN)/ch32fun.mk
flash: cv_flash
clean: cv_clean
endif
deps:
	git clone https://github.com/cnlohr/ch32fun ch32fun && git -C ch32fun checkout -q $(CH32FUN_COMMIT)
test:
	cc -Wall -Wextra -o /tmp/heart_test test_logic.c && /tmp/heart_test
.PHONY: all deps test flash
