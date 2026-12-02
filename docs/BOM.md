# Bill of Materials (skeleton)

> Ordering/LCSC/assembly notes (feeder fees, Do-Not-Place list, ATtiny stock risk): see [SOURCING.md](SOURCING.md).

Prices are rough hobbyist-quantity estimates and will be refined as parts are pinned.
Every line should have ≥2 interchangeable sources before it's considered "final".

## Electronics

| Ref      | Part                          | Qty | Est. $ | Notes / alternates                     |
|----------|-------------------------------|-----|--------|----------------------------------------|
| BT1      | **Protected** Li-ion cell (per case) | 1–2 | 4–9 | 18650 / 21700 / 2×18650∥; internal protection (no on-board IC) |
| —        | Cell contact plates, 12 × 12 mm (spring −, plate +) | 1 pair/cell | 0.30 | Seat in the cap and sled, wired to J2; the case's cell bay is the holder |
| J2       | Battery pads / 2-pin JST        | 1   | 0.05   | B+/B− interface so one board fits all cases |
| U1       | TP4056 charge controller       | 1   | 0.20   | Charges cell from USB (ESOP-8)         |
| J1       | USB-C recept. TYPE-C-31-M-12   | 1   | 0.10   | LCSC C165948 (JLCPCB Basic); 5.1k ×2 on CC |
| U5       | TI TPS2121 priority power MUX  | 1   | 0.66   | USB-priority ORing, 4.5 A, internal ideal diodes (LCSC C485916) |
| U3       | ATtiny85 MCU                   | 1   | 0.60   | Runs off VSYS, no LDO needed            |
| U4       | TI TPS61500 boost LED driver   | 1   | 0.8–1.4 | Analog DIMC pin + programmable OVP; HTSSOP-14 PowerPad |
| Rsense   | LED current-set resistor        | 1   | 0.02   | I = 0.200 V / Rsense; **0.27 Ω** for ~0.74 A |
| C_dimc   | DIMC cap (flicker-free dim)     | 1   | 0.02   | 1 µF on TPS61500 DIMC; PWM goes raw to EN |
| L1       | Sunlord MWSA0603S-100MT 10 µH   | 1   | 0.12   | LCSC C132141; Isat 5.5 A, 7×6.6 mm shielded (Coilcraft XAL7030-103MEC = DK/Mouser alt) |
| D2       | Boost Schottky (~40 V)          | 1   | 0.05   | TPS61500 is non-synchronous              |
| D1       | **Cree XHP50.2 6 V**, 16 mm MCPCB | 1 | 5–9 | 5000 K; DK `XHP50B-...0D0BJ450E` (70 CRI) or Convoy 90-CRI star |
| SW1      | 6 mm tactile, C&K PTS645 SMD   | 1   | 0.15   | LCSC C221880; fp `Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92` |
| —        | Passives (R/C)                 | ~15 | 0.50   | 0603/0805 for hand-soldering           |
| PCB      | 2-layer, 68 × 25.5 mm             | —   | ~2/ea  | At qty 5 from common fabs               |
| **Sub**  |                               |     | **~10–16** |                                     |

## Optics & mechanical

| Item                         | Qty | Est. $ | Notes                              |
|------------------------------|-----|--------|------------------------------------|
| TIR lens: Carclo 10195 (~27°) | 1  | 1.70   | XHP50-matched, medium; oval option 10197 (Mouser/Arrow) |
| Lens holder: Carclo 10425    | 1   | 0.40   | 20 mm hex holder for the optic     |
| Heat plate, 3 mm aluminium, 64 × 60 mm | 1 | 3–6 | Cut or sawn flat, five holes; `mechanical/export/shared/heat_plate.step` |
| Printed case + bar clamp (filament) | ~95–120 cm³ | 2–3 | One of 3 variants; body and bezel ASA, rest PETG/ASA. GoPro fingers are part of the body |
| Printed soft parts (TPU)     | ~1.3 cm³ | 0.05 | Gasket, button boot, USB plug      |
| M3 heat-set inserts          | 7   | 0.50   | 4 mm hole, ≤5.5 mm long; 4 head, 3 cap |
| M3 × 10 socket screws        | 7   | 0.40   | 4 head, 3 cap                      |
| M3 × 16 screws + nuts        | 4   | 0.30   | Bar clamp                          |
| M5 × 20 screw + nut          | 1   | 0.20   | Mount pivot                        |
| M2 × 6 screws                | 4   | 0.10   | Board to sled, self-threading      |
| O-ring AS568-018 (18.77 × 1.78) | 1 | 0.20  | Lens seal                          |
| Neutral-cure silicone, thermal paste | — | 0.30 | Head joints, button boot; MCPCB to plate |

**Rough total: ~$19–29 in parts** (excluding printer/solder time; the mechanical prices are rough estimates), the largest of which are
the cell, LED and heat plate.

## Programming tools (one-time, reusable — NOT per-board)

The board has no ISP connector; firmware flashes onto bare **Tag-Connect TC2030** pads (J4).
You buy these once and reuse them for every board.

| Item | Part # | ~$ | Source | Note |
|------|--------|----|--------|------|
| Tag-Connect cable (no-legs) | **TC2030-IDC-NL** | 34 | Tag-Connect / DigiKey | Pogo-pin "plug of nails" → standard 6-pin (2×3, 0.1″) AVR-ISP socket. Hand-held during flash. |
| (optional) retaining clip | TC2030-CLIP | 5–10 | Tag-Connect | Hands-free retention; else just hold the cable. |
| AVR ISP programmer | **USBasp + 10→6 adapter** | 8–12 | generic (e.g. Amazon B07KKGSSBN) | USBasp ships 10-pin; the bundled 10→6 adapter gives the 6-pin header the TC2030-IDC mates to. |
| — or — | **Arduino as ISP** | 0 | spare Uno/Nano | "ArduinoISP" sketch + a 2×3 male header to mate the cable. Free if you have one. |

Pad/pin order is straight-through standard AVR-ISP-6 (1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RST, 6 GND) —
no swap. (The premium Atmel-ICE route needs a different cable, **TC2030-ICESPI-NL** — overkill here.)

**Tools total: ~$45 once** (TC2030-IDC-NL + USBasp), or ~$34 if you already have an Arduino.
