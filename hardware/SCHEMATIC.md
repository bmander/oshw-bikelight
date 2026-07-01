# Schematic definition (component + net spec)

This is the **logical design**: every component, its KiCad symbol + footprint + value, the
ATtiny85 pin map, computed component values, and a net-by-net connection plan. Transcribe
into the KiCad schematic editor, then place/route in the GUI.

All ⚠ items are **resolved against datasheets** (cited in `../docs/RESEARCH-NOTES.md`),
including the power path (TI **TPS2121** priority MUX, locked). This spec is complete enough
to transcribe into KiCad.

> **Component-reduction pass applied (40 parts, from 56).** Removed 11 redundant/optional
> passives (status LEDs D4/D5/R6/R7, NTC RT1/R14, button pull-up R10 → ATtiny internal, MCU
> bulk C2, RESET cap C3, VIN HF cap C6, TPS2121 CP2 cap C14), **plus the discrete protection
> block** (DW01A/FS8205/R4/R5/C4) by requiring a **protected 18650** — which also merges `B-`
> into a single `GND`. Kept all load-bearing parts (COMP, OVP, soft-starts, CP2 divider, BAT
> cap) and the battery-monitor divider R12/R13 (firmware low-battery alert on the main beam).
> Later added **R15** (1 kΩ ST-isolation for clean in-circuit ISP flashing) → **41 parts**.
> SKiDL source `skidl/bikelight.py` reflects this; rationale in `../docs/RESEARCH-NOTES.md`.

---

## Key facts that shaped this (confirmed)

- **TPS61500 dimming = PWM on EN + cap on DIMC.** Feed the **raw ATtiny PWM** (200 Hz–40 kHz,
  ≥1 % duty) to **EN (pin 4)**. Put **C_dimc = 1 µF on DIMC (pin 6)**; the chip filters the
  reference internally (25 kΩ + C_dimc) so the **LED current is steady DC** — no flicker, no
  external RC filter. `I_LED = (0.2 V / Rsense) × duty`. (SLVS893F §7.4.2.)
- **EN is also the on/off.** Hold it low >10 ms → shutdown, **I_SD ≤ 1.5 µA**. So **one MCU pin
  does brightness *and* power** — no separate EN line.
- **Power path = TPS2121 priority MUX.** IN1=USB(VBUS), IN2=VBAT, OUT=VSYS. USB has hard
  priority (PR1/CP2 dividers), so on USB the cell is isolated from VSYS and charges via the
  TP4056; off USB it switches to the cell in ~5 µs. Internal ideal diodes, 4.5 A, 56 mΩ — no
  external FET/Schottky. Its **ST pin** gives USB-present sensing for the MCU (replaces a divider).

---

## Nets

| Net | Meaning |
|-----|---------|
| `VBUS` | USB-C 5 V input |
| `VBAT` | Protected battery + (3.0–4.2 V) |
| `VSYS` | System rail (boost + MCU); = VBUS−Vd on USB, else VBAT |
| `GND` | Ground (cell−; single ground — protection is in the cell) |
| `SW` | Boost switch node |
| `VLED+` | Boost output / LED string anode (~5.7 V at 0.74 A) |
| `VLED-` | LED cathode → top of Rsense (FB sense) |
| `PWM` | ATtiny OC0A → TPS61500 EN (brightness + on/off) |
| `VBAT_S` | Divided VBAT → ADC |
| `USB_S` | TPS2121 ST pin → MCU, "USB present / on battery" |
| `BTN` | Button (active-low, pulled up) |
| `RST` `MOSI` `MISO` `SCK` | ICSP (shared with PB5/PB0/PB1/PB2) |

---

## TPS61500 pinout (HTSSOP-14 PowerPad) — confirmed SLVS893F §5

| Pin | Name | Connect to |
|-----|------|-----------|
| 1,2 | SW | L1 ↔ D2 anode (`SW`) |
| 3 | VIN | `VSYS` (+ Cin) |
| 4 | EN | `PWM` (from ATtiny OC0A) — dim + on/off |
| 5 | SS | Css 47 nF → GND |
| 6 | DIMC | C_dimc 1 µF → GND (enables flicker-free analog dim) |
| 7 | AGND | `GND` |
| 8 | COMP | Cc 470 nF → GND (no series R per datasheet) |
| 9 | FB | `VLED-` (top of Rsense) |
| 10 | FREQ | Rfreq 82 kΩ → GND (~1.2 MHz) |
| 11 | OVP | Rov1/Rov2 divider junction (~7.3 V trip) |
| 12,13,14 | PGND | `GND` |
| pad | thermal | `GND` + thermal vias |

---

## Component list

### Power input + charging  (protection is in the cell — use a PROTECTED 18650)
| Ref | Part | Symbol | Footprint | Value/Notes |
|-----|------|--------|-----------|-------------|
| J1 | USB-C 2.0 16P, **TYPE-C-31-M-12** (LCSC C165948, JLCPCB **Basic**) | `Connector:USB_C_Receptacle_USB2.0_16P` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | part-specific stock fp ✅ |
| R1,R2 | CC pulldowns (one per CC) | `Device:R` | `R_0805` | **5.1 kΩ** CC1(A5)→GND, CC2(B5)→GND |
| U1 | TP4056 charger (ESOP-8) | `bikelight:TP4056` | `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm` | EP→GND; see footprint note |
| R3 | TP4056 PROG | `Device:R` | `R_0805` | **1.2 kΩ** → ~1 A (2.4 kΩ→~0.5 A) |
| J2 | Battery lead → case holder | `Connector_Generic:Conn_01x02` | JST-PH 2-pin | protected cell +/− → VBAT/GND |

> **Protection is in the cell.** A protected 18650's internal PCB does over-charge/discharge/
> over-current cutoff (trip ≫ our ~2.3 A peak), so there's no discrete DW01A/FS8205 on board and
> the cell wires straight to `VBAT`/`GND` (single ground). If you'd rather use *unprotected*
> cells, the `bikelight:DW01A` + `bikelight:FS8205A` symbols are still in the library — re-add
> the standard protection block (see `../docs/RESEARCH-NOTES.md`).

### Power path (TPS2121 priority MUX) — confirmed SLVSEA3F
| Ref | Part | Symbol | Footprint | Value/Notes |
|-----|------|--------|-----------|-------------|
| U5 | TI **TPS2121RUXR** (LCSC C485916) | `bikelight:TPS2121` | `bikelight:TPS2121_RUX0012A_VQFN-HR-12` | USB-priority power MUX ✅ |
| R_pr1a | PR1 top (IN1→PR1) | `Device:R` | `R_0805` | **5.1 kΩ** |
| R_pr1b | PR1 bottom (PR1→GND) | `Device:R` | `R_0805` | **5.1 kΩ** |
| R_cp2a | CP2 top (IN2→CP2) | `Device:R` | `R_0805` | **6.8 kΩ** (Basic; ~6.65 k) |
| R_cp2b | CP2 bottom (CP2→GND) | `Device:R` | `R_0805` | **5.1 kΩ** |
| R_ilim | ILIM set | `Device:R` | `R_0805` | **30 kΩ** → ~3.5 A limit |
| C_ss | soft-start | `Device:C` | `C_0805` | **100 nF** → GND |
| C_in1a,C_in1b | IN1 (USB) caps | `Device:C` | `C_0805`/`C_1206` | 1 µF + **10 µF** (cable ring) |
| C_in2 | IN2 (batt) cap | `Device:C` | `C_0805` | 1 µF |
| C_o1,C_o2 | OUT (VSYS) caps | `Device:C` | `C_0805`/`C_1210` | 1 µF + **100 µF** (switchover hold-up) |

### TPS2121 pinout (VQFN-HR-12 RUX) — confirmed SLVSEA3F §6
| Pin | Name | Connect to |
|-----|------|-----------|
| 1,8 | OUT | `VSYS` (tie both) + C_o1/C_o2 |
| 2 | IN2 | `VBAT` + C_in2 |
| 3 | CP2 | R_cp2a/R_cp2b junction |
| 4 | OV2 | `GND` (OV disabled) |
| 5 | OV1 | `GND` (OV disabled) |
| 6 | PR1 | R_pr1a/R_pr1b junction |
| 7 | IN1 | `VBUS` + C_in1a/C_in1b |
| 9 | ST | → **R15 (1 kΩ)** → `USB_S` (MCU PB1). Series R isolates ST so an ISP programmer can drive PB1/MISO during flashing (internal pull-up on ST; no pull-up needed on PB1). |
| 10 | ILIM | R_ilim → GND |
| 11 | SS | C_ss → GND |
| 12 | GND | `GND` |

> **No thermal pad** — the RUX HotRod package has only the 12 perimeter lands (heat/current
> leaves via the 4 large OUT/IN lands). So the symbol has **12 pins, not 13** (no EP pin).

### Boost LED driver (TPS61500) — values confirmed §8.2 / Tables 2,4
| Ref | Part | Symbol | Footprint | Value/Notes |
|-----|------|--------|-----------|-------------|
| U4 | TI **TPS61500PWPR** (LCSC C71160) | `bikelight:TPS61500` | `Package_SO:Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.155x3.255mm_ThermalVias` | ✅ KiCad 10 name |
| L1 | **Sunlord MWSA0603S-100MT** (LCSC C132141) | `Device:L` | `bikelight:L_Sunlord_MWSA0603S_7.0x6.6mm` | **10 µH**, Isat 5.5 A, DCR ~68 mΩ, 7.0×6.6 mm shielded. Alt: Coilcraft XAL7030-103MEC (DK/Mouser) |
| D2 | Catch Schottky | `Device:D_Schottky` | `D_SMA` | SS34 / SS3P6L (≥40 V) |
| Rsn | LED sense | `Device:R` | `R_1206` (≥0.25 W) | **0.27 Ω** → I_LED ≈ 0.74 A (~700 lm) |
| Cin | VIN cap | `Device:C` | `C_1206` | 10 µF (one ceramic) |
| Cout | VOUT cap | `Device:C` | `C_1206` | 10 µF |
| Rfreq | FREQ set | `Device:R` | `R_0805` | **82 kΩ** (~1.2 MHz) |
| Cc | COMP cap | `Device:C` | `C_0805` | **470 nF** (no series R) |
| Css | soft-start | `Device:C` | `C_0805` | **47 nF** |
| C_dimc | DIMC cap | `Device:C` | `C_0805` | **1 µF** (flicker-free dim) |
| Rov1 | OVP top | `Device:R` | `R_0805` | **51 kΩ** (Basic; ~49.9 k) |
| Rov2 | OVP bottom | `Device:R` | `R_0805` | **10 kΩ** → ~7.5 V trip |

### MCU + UI + sensing
| Ref | Part | Symbol | Footprint | Value/Notes |
|-----|------|--------|-----------|-------------|
| U3 | ATtiny85 | `MCU_Microchip_ATtiny:ATtiny85-20S` (SOIC; `-20P` for DIP) | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | |
| C1 | MCU decap | `Device:C` | `C_0805` | 100 nF (single; bulk on VSYS elsewhere) |
| SW1 | Mode button, C&K PTS645 6 mm (LCSC C221880) | `Switch:SW_Push` | `Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92` | active-low; **internal** pull-up |
| R11 | RESET pullup | `Device:R` | `R_0805` | 10 kΩ (noise immunity) |
| R15 | ST series (ISP isolation) | `Device:R` | `R_0805` | **1 kΩ**: U5 ST → PB1, lets a programmer override ST on PB1/MISO during in-circuit flashing |
| R12,R13 | VBAT divider | `Device:R` | `R_0805` | **1 MΩ / 300 kΩ** (µA drain) |
| J4 | AVR ISP — **bare Tag-Connect pads** (no connector) | `Connector_Generic:Conn_02x03_Odd_Even` | `Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical` | flash via TC2030 clip; pads 1–6 = MISO/VCC/SCK/MOSI/RST/GND |

> `USB_S` now comes from the TPS2121 **ST pin** (no divider needed) — HIGH = USB/no-source,
> LOW = on battery.

### Off-board
| Ref | Part | Notes |
|-----|------|-------|
| D1 | **Cree XHP50.2 6 V** emitter, 16 mm MCPCB | VLED+/VLED− via J3 (`Conn_01x02`); Carclo 10195 optic + 10425 holder |
| J3 | LED pigtail | 2-pin to LED star |

---

## ATtiny85 pin map

PB0–PB4 usable (PB5 = RESET). EN-as-dim freed a pin vs. the draft, so `USB_S` is back (optional).

| Pin | Port | Function | Also |
|-----|------|----------|------|
| 1 | PB5 | `RST` (R11 pullup) | ICSP RESET |
| 2 | PB3 | `VBAT_S` (ADC3) | — |
| 3 | PB4 | spare (ADC2) — was NTC | — |
| 4 | GND | `GND` | — |
| 5 | PB0 | `PWM` (OC0A) → TPS61500 EN | ICSP MOSI |
| 6 | PB1 | `USB_S` (VBUS-present from ST) | ICSP MISO |
| 7 | PB2 | `BTN` (INT0, **internal** pullup, SW1→GND) | ICSP SCK |
| 8 | VCC | `VSYS` | — |

> **Flashing:** PB0/PB1/PB2 are shared with MOSI/MISO/SCK, so flash with the **button released**.
> The **R15 series resistor** isolates the TPS2121 ST pin, so the programmer can drive PB1/MISO
> cleanly **regardless of USB state** (no need to unplug or keep USB connected). The board must be
> powered during flashing (USB or cell); set the programmer not to also drive VCC. The simplest
> option is still to **pre-flash the ATtiny before assembly**. The board's USB-C is power-only —
> not a programming port; all flashing is via the **J4 Tag-Connect (TC2030) ISP pads** — no
> connector is populated; a spring-pin clip presses onto the pads for the few seconds of flashing.

---

## Connection plan (net → pins)

**`VBUS`**: J1 A4/A9/B4/B9 · U1.4 VCC · U5.7 IN1 · C_in1a/C_in1b · R_pr1a (PR1 top)
**`VBAT`**: J2.1 (protected cell+) · U5.2 IN2 · C_in2 · U1.5 BAT · R12 (divider top) · R_cp2a (CP2 top)
**`VSYS`**: U5.1/8 OUT · C_o1/C_o2 · U4.3 VIN · U3.8 VCC · Cin · C1 · R11 pullup
**`SW`**: U4.1/2 · L1 · D2 anode
**`VLED+`**: D2 cathode · Cout · J3.1 · Rov1 top
**`VLED-`**: J3.2 · Rsn top · U4.9 FB
**`GND`**: J2.2 (cell−) · U1.3 + EP · U4.7/12/13/14 + pad · U5.12 + pad · U3.4 · Rsn/Rov2/R13 + R_pr1b/R_cp2b/R_ilim bottoms · all decaps · J1 GND/shield
**TPS2121 control**: PR1(U5.6)=R_pr1a/R_pr1b jct ; CP2(U5.3)=R_cp2a/R_cp2b jct ; OV1(U5.5)→GND ; OV2(U5.4)→GND ; ILIM(U5.10)→R_ilim→GND ; SS(U5.11)→C_ss→GND
**`PWM`**: U3 PB0 → U4.4 EN
**OVP**: Rov1/Rov2 junction → U4.11
**SS**: Css → U4.5 ; **COMP**: Cc → U4.8 ; **FREQ**: Rfreq → U4.10 ; **DIMC**: C_dimc → U4.6
**`VBAT_S`**: R12/R13 junction → U3 PB3
**`USB_S`**: U5.9 ST → R15 (1 kΩ) → U3 PB1 · J4.1 MISO
**`BTN`**: U3 PB2 · SW1→GND (internal pull-up)
**`RST`**: U3 PB5 · R11→VSYS · J4 RESET
**ICSP J4**: MISO=PB1, VCC=VSYS, SCK=PB2, MOSI=PB0, RST=PB5, GND
**TP4056 status**: U1.8 CE→VBUS ; U1.1 TEMP→GND ; U1.6 STDBY / U1.7 CHRG **unused** (LEDs removed)

### Battery
- **Protected 18650** in the case holder → J2.1 = cell+ (`VBAT`), J2.2 = cell− (`GND`). The cell's
  internal protection PCB handles over-charge/discharge/over-current; single ground, no `B-` net.
- *Optional discrete-protection variant (for unprotected cells):* re-add `bikelight:DW01A` +
  `bikelight:FS8205A` per the reference circuit in `../docs/RESEARCH-NOTES.md` — DW01A VDD←330Ω←cell+,
  100nF VDD–VSS, VM←1kΩ←P−, OD→G1, OC→G2; FETs in the low side between cell− (B−) and P− (GND).

---

## Power path (TPS2121, locked)

The path must carry the boost's **~2.1–2.3 A from the cell at low battery / full brightness**
(7 W ÷ ~3.0–3.3 V). The **TPS2121** (4.5 A, 56 mΩ, internal ideal diodes) carries it with margin
and does USB-priority ORing in one chip — no external FET or Schottky.

- **IN1 = USB priority** via PR1 (5.1 k/5 k off VBUS) vs **CP2** (6.65 k/5 k off VBAT) in the
  **XCOMP fast-switchover** config → ~5 µs handover, so the 100 µF OUT cap holds the VSYS dip to
  ~0.13 V. (VREF mode — CP2→GND — also works but needs a huge OUT cap; not used.)
- **ILIM = 30 kΩ → ~3.5 A** limit (`I_LM = 65.2 / R_ILIM^0.861`), above 2.5 A, below the 4.5 A rating.
- No master enable — always on when an input is valid (UVLO 2.65 V). OV1/OV2 → GND.
- **ST pin = USB-present** sense to the MCU (PB1), no divider needed.
- **MCP73871 was rejected** (its path maxes ~2 A < our 2.3 A) — see `RESEARCH-NOTES.md`.
- A **protected cell** is still required — the MUX has no load-side over-discharge cutoff.

---

## Computed values
- **Rsense** = 0.2 V / 0.74 A = **0.27 Ω** (≥0.25 W). I_LED = (0.2/Rsense)×duty. (XHP50 6 V, ~700 lm)
- **OVP** ~7.5 V: Rov1 **51 kΩ**, Rov2 **10 kΩ** (ref 1.229 V).
- **TPS61500 app**: L1 10 µH/≥3.6 A, Rfreq 82 kΩ, Cc 470 nF, Css 47 nF, C_dimc 1 µF, Cin/Cout 10 µF, D2 SS34.
- **PWM**: 200 Hz–40 kHz, ≥1 % duty, raw (unfiltered) to EN.
- **USB-C CC**: 5.1 kΩ ×2 (CC1=A5, CC2=B5, separate). **TP4056 PROG** 1.2 kΩ ≈ 1 A; TEMP→GND; CE→VBUS.
- **VBAT divider** 1 MΩ/300 kΩ.
- **TPS2121**: PR1 5.1 k/5 k (off VBUS), CP2 6.65 k/5 k (off VBAT) + 1 µF, ILIM 30 kΩ, SS 100 nF,
  IN1 1 µF+10 µF, IN2 1 µF, OUT 1 µF+100 µF.

## Footprint notes
- **TP4056** `SOIC-8-1EP_..._EP2.29x3mm`: closest stock fp (what most OSS TP4056 boards use). The
  part's real die pad is ~2.7×2.0 mm (wider/shorter than the 2.29×3.0 land) — EP still ties to the
  GND pour and clears the signal pads; fine. For pixel-exact, draw a custom 2.7×2.0 EP. Don't use
  the no-EP `SOIC-8` (loses the thermal pad → earlier charge-current foldback).
- **TPS61500** uses `Package_SO:Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.155x3.255mm_ThermalVias`
  (the KiCad 10 name; thermal land = TI's exact 3.4×5 mm, with the via array already in the footprint).
- **TPS2121** has **no thermal pad** (RUX HotRod) — 12 pins/pads only; GND is pin 12.

## Remaining to-dos (all symbols + footprints now resolved)
1. ✅ **Symbols built** — `symbols/bikelight.kicad_sym`: TPS61500, TPS2121, TP4056 (+ DW01A,
   FS8205A available for the unprotected-cell variant). All other parts use stock KiCad symbols.
2. ✅ **Footprints resolved** — TPS2121 custom (`bikelight.pretty`); TPS61500/TP4056/USB-C/button +
   all jellybeans use confirmed stock KiCad footprints (see component list + footprint notes).
3. Use a **protected 18650** (the default build has no on-board protection IC).
4. Current-limit sanity (already computed): 0.74 A / ~5.7 V from Vin 3.0 V → peak inductor ≈1.7 A vs
   TPS61500 3 A min I_LIM → ~43 % margin. LED = Cree XHP50.2 6 V; optic = Carclo 10195 + 10425.
5. ✅ **L1 picked** — Sunlord MWSA0603S-100MT (custom footprint built). Optionally pin exact
   cap part numbers/voltage ratings, but generic 0805/1206 ceramics at the listed values are fine.
