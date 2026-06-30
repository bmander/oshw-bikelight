# Firmware

Dead-simple one-button ATtiny85 firmware: a few brightness levels, blink patterns,
and a firmware low-battery warning shown on the main beam. Bare-metal C on avr-libc —
no Arduino framework, ~one screen of code.

## How brightness works

Brightness is a **PWM on the TPS61500 EN pin** (PB0/OC0A). The driver's DIMC cap filters
that to **steady DC LED current** — so the beam is flicker-free, not chopped. Duty = brightness;
holding EN low turns the driver fully off (1.5 µA). See `../docs/RESEARCH-NOTES.md`.

## UI

| Input | Action |
|-------|--------|
| Press from OFF | Turn ON at last level |
| Short press (ON) | Next brightness: low → med → high |
| Double-click (ON) | Next pattern: steady → slow → fast → pulse |
| Hold ≥ 0.8 s (ON) | Turn OFF |
| Low battery (on cell) | Clamp to low + periodic "stutter", then graceful cutoff |

Level and pattern persist in EEPROM. Low-battery warning is **suppressed on USB** (the TPS2121
`ST` pin on PB1 tells the MCU it's plugged in). VBAT is read on PB3 against the ATtiny's 1.1 V
bandgap reference, so the reading is absolute regardless of the system rail.

## Pin map

```
PB0 OC0A -> TPS61500 EN     PB3 ADC3 <- VBAT sense
PB1      <- TPS2121 ST      PB4      spare
PB2      <- button (GND)    PB5      RESET
```

## Build

Needs an AVR toolchain (`avr-gcc`, `avr-objcopy`, `avr-size`):

```sh
make           # builds bikelight.hex and prints flash/RAM usage
make flash     # flash via USBasp (edit -c for your programmer)
make clean
```

The ATtiny85 runs at its **factory-default 1 MHz** (CKDIV8) — no fuse changes needed; just flash.

## Flashing

Any AVR ISP programmer (USBasp, or an Arduino-as-ISP) via the **J4 Tag-Connect TC2030 pads** — no
connector is populated; a spring-pin clip (**TC2030-IDC-NL**) presses on to flash. The clip +
programmer are one-time reusable tools — see the "Programming tools" table in `../docs/BOM.md`.
PB0/PB1/PB2 are shared with MOSI/MISO/SCK, so flash with the **button released**. The board's R15
series resistor isolates the TPS2121 ST pin, so PB1/MISO flashes cleanly regardless of USB state;
the board just needs power (USB or cell) and the programmer should not also drive VCC. Simplest of
all is to pre-flash the ATtiny before assembly. The USB-C port is power-only — not a programming port.
