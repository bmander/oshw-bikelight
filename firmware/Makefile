# oshw-bikelight ATtiny85 firmware
MCU    = attiny85
F_CPU  = 1000000UL
TARGET = bikelight

CC      = avr-gcc
OBJCOPY = avr-objcopy
SIZE    = avr-size
CFLAGS  = -mmcu=$(MCU) -DF_CPU=$(F_CPU) -Os -Wall -Wextra -std=gnu11 \
          -ffunction-sections -fdata-sections
LDFLAGS = -Wl,--gc-sections

all: $(TARGET).hex size

$(TARGET).elf: src/main.c
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $<

$(TARGET).hex: $(TARGET).elf
	$(OBJCOPY) -O ihex -R .eeprom $< $@

size: $(TARGET).elf
	$(SIZE) --mcu=$(MCU) -C $<

# Flash with a USBasp (adjust -c for your programmer)
flash: $(TARGET).hex
	avrdude -c usbasp -p t85 -U flash:w:$<:i

clean:
	rm -f $(TARGET).elf $(TARGET).hex

.PHONY: all size flash clean
