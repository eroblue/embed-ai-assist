CFLAGS = -mcpu=cortex-m3 -mthumb -Os -g -ffreestanding -Wall -Wextra
SRC := $(wildcard App/Src/*.c Drivers/BSP/Src/*.c)
HEADERS := $(wildcard App/Inc/*.h Drivers/BSP/Inc/*.h)
all: build/Boot.bin build/Boot.hex

build/Boot.elf: $(SRC) $(HEADERS) vectors.S boot.ld
	@mkdir -p build
	arm-none-eabi-gcc $(CFLAGS) -nostdlib -Tboot.ld -IApp/Inc -IDrivers/BSP/Inc vectors.S $(SRC) -o $@

build/Boot.bin: build/Boot.elf
	arm-none-eabi-objcopy -O binary $< $@

build/Boot.hex: build/Boot.elf
	arm-none-eabi-objcopy -O ihex $< $@

clean:
	$(RM) build/Boot.elf build/Boot.bin build/Boot.hex
