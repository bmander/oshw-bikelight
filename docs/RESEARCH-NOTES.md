# Research notes (datasheet citations)

Sources behind the locked design decisions. Verify the specific LCSC variant you order
against these before committing to copper (clone parts occasionally swap labels).

## TPS61500 boost LED driver — TI SLVS893F (Rev F, May 2019)
Datasheet: https://www.ti.com/lit/ds/symlink/tps61500.pdf · Product: https://www.ti.com/product/TPS61500

- **Dedicated LED driver:** regulates **FB to 200 mV** across a low-side sense resistor;
  `I_LED = 0.2 V / Rsense` (§7.1, §8.2.1.2.2).
- **Pinout (HTSSOP-14 PWP):** 1,2 SW · 3 VIN · 4 EN · 5 SS · 6 DIMC · 7 AGND · 8 COMP ·
  9 FB · 10 FREQ · 11 OVP · 12,13,14 PGND · pad AGND (§5).
- **Dimming (§7.4.1–7.4.2, Fig 8–9):** brightness command is a **PWM on EN**. With a cap on
  **DIMC (≥100 nF, 1 µF rec.)** the chip chops + internally filters the 200 mV *reference*
  (internal 25 kΩ + C_dimc), so **LED current is steady DC** (flicker-free analog dim):
  `I_LED = (0.2/Rsense) × duty`. DIMC floating = pure PWM (chopped) dimming. **No external
  RC on the PWM line.** PWM range **200 Hz–40 kHz**, **≥1 % duty**.
- **EN (§6.5, §7.3.3):** logic enable, V_IH ≥1.2 V / V_IL ≤0.4 V, ~800 kΩ internal pulldown
  (floats off). Low >10 ms → shutdown, **I_SD ≤ 1.5 µA**. (EN doubles as the dim pin.)
- **App values (§8.2, Tables 2 & 4):** L 4.7–22 µH (10 µH typ, ≥3.6 A sat) · Rfreq **80 kΩ**
  → ~1.2 MHz · COMP **470 nF** (no series R) · SS **47 nF** · Cin ~10 µF · Cout 4.7–10 µF ·
  Schottky ≥40 V (SS3P6L/SS34).
- **OVP (§7.3.5, §8.2.1.2.1):** programmable; ref **1.229 V**; `V_OVP = 1.229 × (Rtop/Rbot + 1)`.
  ~7.36 V → Rtop 49.9 kΩ, Rbot 10 kΩ.
- **Current-limit margin:** I_LIM min **3.0 A** / typ 3.8 A (§6.5). With the real XHP50 (Vout
  ~5.7 V at 0.74 A), Vin 3.0 V → avg input ~1.6 A, peak inductor ~1.7 A → **~43 % margin** under
  the 3.0 A floor, holding flat to the bottom of the battery. (Earlier 0.9 A/6.6 V figures assumed
  a 6.4 V string; the actual emitter is more efficient, so 700 lm is comfortable here.)
- **Availability (Jun 2026):** TI ACTIVE. **LCSC C71160** (TPS61500PWPR) ~2.66k stock ~$1.37
  (JLCPCB Extended). DigiKey ~$2.08. Mouser/TME stocked. *Stock is shallow — buy margin.*

## LED emitter + TIR optic — Cree XHP50.2 6 V + Carclo 20 mm
Datasheet: Cree XLamp XHP50.2 CLD-DS150. The 6 V variant (order prefix `XHP50B…0D0…`) is two
dies in series, 5×5 mm package/LES, max 3.0 A — the de-facto commodity 6 V flashlight emitter.
- **At ~0.74 A:** Vf ≈ 5.4–5.5 V @ 85 °C (string ~5.7 V incl. 0.2 V sense); ~57 % of the 1.4 A
  reference flux → **~700 lm**. (At 0.9 A it's ~800 lm; 0.74 A is the chosen ~700 lm point.) Only
  ~25 % of max current → cool, efficient. **Correction to earlier guess:** Vf is ~5.5 V (not 6.4 V),
  so 700 lm needs only ~0.74 A and the boost has big margin.
- **Order (DigiKey-stocked, 70 CRI):** `XHP50B-00-0000-0D0BJ450E` 5000 K (~$4.68, 800+ stk) or
  `…0D0BJ440E` 4000 K. **High-CRI (80/90) 6 V parts are valid codes but special-order** — get
  90-CRI neutral pre-mounted via **Convoy** (6 V XHP50.2/.3 HI R9050 on 16 mm DTP copper star),
  or MTN Electronics XHP50.2 16 mm stars. No commodity non-Cree 6 V 5×5 mm alternative exists.
- **Optic:** Cree XHP50's big LES needs ≥20 mm TIR. **Carclo 10195** (20 mm, ~27° medium, frosted,
  ~$1.70, Mouser/Arrow) + **Carclo 10425** hex holder (~$0.40). Oval "street" option: **Carclo
  10197** (~45×20°). Carclo not on DigiKey; well-stocked at Mouser/Arrow.
- **Mechanical:** Carclo 20 mm body is ~21.8 mm OD → **light-head inner Ø ≥ ~24–26 mm**.
- **No commodity StVZO sharp-cutoff TIR exists for the XHP50** (LEDiL FILIPPA-STVZO is for small
  single-die LEDs). A true cutoff would require a 3 V single-die emitter, breaking the 6 V/boost
  path — so the elliptical Carclo is the accepted "street" answer.

## TP4056 Li-ion charger (ESOP-8) — NanJing TOPPOWER (LCSC C16581)
- **Pinout:** 1 TEMP · 2 PROG · 3 GND · 4 VCC(4–8 V) · 5 BAT · 6 STDBY · 7 CHRG · 8 CE · EP→GND.
- **Charge current:** `I_CHG = 1200 / R_PROG(kΩ)` → **1.2 kΩ ≈ 1 A**, 2.4 kΩ ≈ 0.5 A. Term ≈ I/10.
- **TEMP unused:** tie to **GND** (conventional disable). **CE:** tie **VCC** (always enabled).
- **CHRG/STDBY:** open-drain to GND (sink); LED from VCC→R→pin. CHRG low=charging, STDBY low=done.

## DW01A + FS8205A single-cell protection — Fortune Semiconductor
- **DW01A (SOT-23-6):** 1 OD · 2 VM/CS · 3 OC · 4 TD(NC) · 5 VDD · 6 VSS. OD/OC drive the FET gates.
- **FS8205A (SOT-23-6, dual N-FET, common drain):** 1 S1 · 2 G1 · 3 S2 · 4 G2 · 5 D2 · 6 D1.
- **Reference circuit:** P+ = cell+ (high side passes through). Low side: cell− → FS8205 S1;
  S2 → P−; D1↔D2 common drain. DW01A VDD ← 330 Ω ← cell+, 100 nF VDD–VSS, VSS → cell−,
  VM ← 1 kΩ ← P−, OD → G1, OC → G2. **GND of the board = P−.**
- Thresholds: OV ~4.25–4.3 V, UV 2.4 V (release 3.0 V), OC sense ~150 mV.

## USB-C receptacle — TYPE-C-31-M-12 (Korean Hroparts, LCSC C165948, JLCPCB Basic)
- 16-pin USB2.0, ~$0.08–0.10, footprint `Connector_USB:USB_C_Receptacle_USB2.0_16P`.
- VBUS = A4/A9/B4/B9; GND = A1/A12/B1/B12 + shield; **CC1 = A5, CC2 = B5**.
- **Sink:** 5.1 kΩ from **each** CC to GND (two resistors, not bridged). D+/D− unused.
- Watch the short THT shield legs (~0.9 mm) — ensure plated/filled or the part can shear.
- Alt: U262-161N-4BVC11 (XKB), same footprint.

## MCP73871 integrated power-path charger — Microchip DS22090B — RULED OUT (current)
- Variant MCP73871-2CCI/ML (QFN-20, 4.2 V, 6 h timer + LBO @3.1 V). `I_REG = 1000/R_PROG1(kΩ)`.
  Power-path is automatic/glitch-free: OUT = IN−(I·0.2 Ω) on USB (system priority, cell takes
  surplus), OUT ≈ VBAT on battery (§4.2, §5.1.1).
- **Blocker (§6.1.1.7, p.27):** the VBAT→OUT ideal diode is rated **~2 A max, recommended <1 A**,
  with thermal shutdown above that. Our boost draws **~2.1–2.3 A from the cell at low battery /
  full brightness** → exceeds the rating → foldback exactly when full output is wanted. The part
  targets sub-1 A systems, not a ~7 W light.
- **Also:** no load-side over-discharge cutoff (UVLO is input-side; LBO is just a flag) — would
  still need DW01A/FS8205 anyway (§4.1, §3.13).
- LCSC C5121473 ~$2.6 (Extended), only ~158 stock; Digikey ~$2.4. Shallow stock too.
- **Decision:** not suitable at our current. Use a power path sized for ~2.5 A (below).

## TPS2121 priority power MUX — TI SLVSEA3F — CHOSEN power path
Datasheet: https://www.ti.com/lit/ds/symlink/tps2121.pdf · LCSC C485916 (TPS2121RUXR, ~$0.66).
- Single-chip 2:1 priority mux, **internal back-to-back ideal-diode FETs** (no ext FET/Schottky),
  **4.5 A continuous, 56 mΩ**, 2.8–22 V, ~5 µs break-before-make (§7.3, §7.5). Carries our ~2.3 A.
- **Pinout (VQFN-HR-12 RUX, §6):** 1,8 OUT · 2 IN2 · 3 CP2 · 4 OV2 · 5 OV1 · 6 PR1 · 7 IN1 ·
  9 ST · 10 ILIM · 11 SS · 12 GND · pad GND. No EN/CP1/SEL on the TPS2121.
- **USB(IN1) priority, XCOMP fast mode (Table 9-3 §9.5, §10.3):** PR1 = 5.1 k/5 k off IN1(USB),
  CP2 = 6.65 k/5 k off IN2(VBAT) (CP2 cap dropped in v1.1); selects IN1 while PR1 > CP2 (USB ≈2.48 V > batt ≈1.3–1.8 V).
  USB removed → IN1 < UVLO → hands to battery. Fast 5 µs switch keeps OUT dip small.
- **ILIM (Eq.2 §9.3.2):** `I_LM = 65.2 / R_ILIM^0.861`; **30 kΩ → ~3.5 A** (18–100 kΩ valid). Pin 10→GND.
- **Caps (§11):** IN1 1 µF+10 µF (USB cable ring), IN2 1 µF, OUT 1 µF + **100 µF** (5 µs×2.5 A → ~0.13 V dip).
  SS 100 nF (inrush). OV1/OV2→GND (no master enable; always on at valid input).
- **ST (pin 9):** open-drain + internal pull-up (no ext R); HIGH = USB/IN1 or hi-Z, LOW = battery →
  use as the MCU's USB-present sense. Runs with no cell (OUT comes up from IN1 alone, §9.5).

## Discrete load-share (AO3401) — superseded by TPS2121 (kept for reference)
- **Orientation:** must be **S = VSYS, D = VBAT** (datasheet body diode anode=drain). Reversed
  (S=VBAT/D=VSYS) the body diode conducts VSYS→VBAT whenever USB is present → uncontrolled
  charge bypassing TP4056. Correct orientation: body diode conducts battery→system (clean
  handover) and blocks system→battery.
- **Gate drive:** a 100 k/100 k divider only reaches ~2.5 V → P-FET partially on. Pull the gate
  to **near-full VBUS** to turn off (strong pull-up to VBUS, weak pull-down to GND), and note
  VSYS ≈ VBUS−Vd(Schottky), so keep that drop small or add an inverter NMOS. Bulk cap on VSYS
  to ride the handover. Vgs rating fine (±12 V vs ~4.2 V seen).
- **Cleaner alternative:** MCP73871 integrates charging + system-priority power path in one IC.

## Component-reduction pass (v1.1) — datasheet-verified removals
Reduced 56 → 45 parts. Removed (no/low downside, all datasheet-supported):
- **R10** button pull-up → ATtiny85 internal pull-up on PB2 (20–50 kΩ, Atmel-2586Q §10.1).
- **C3** RESET cap → not required; cleaner ISP (and mandatory-gone for debugWIRE, §18.3).
- **C2** MCU bulk → C1 (100 nF) suffices; VSYS bulk is elsewhere.
- **C6** TPS61500 VIN HF cap → one ceramic on VIN suffices (SLVS893F §8.2.1.2.8, §10.1).
- **C14** TPS2121 CP2 cap → TI's XCOMP reference design (Fig 10-9) has no CP2 cap.
- **D4/D5/R6/R7** charge-status LEDs → optional indicators (product choice).
- **RT1/R14** NTC thermal sensing → low value at ~4 W (was a 7 W feature); PB4 left spare.

Kept (verified load-bearing):
- **C17** COMP 470 nF — TPS61500 has no internal comp; loop unstable without it (§8.2.1.2.7).
- **Rov1/Rov2** OVP — open-LED protection; LED is on a removable connector. OVP abs-max 3 V → never tie to a rail.
- **R22/R23** TPS2121 CP2 divider — needed for XCOMP fast switchover (5 µs); VREF mode (drop divider) → 1.6 V VSYS dip at 1.6 A / 100 µF.
- **C8** TP4056 BAT cap — cell is isolated from BAT by the protection FETs, so it doesn't substitute.
- **C15** TPS2121 SS, **C18** TPS61500 SS — soft-start/inrush; kept. **R11** RESET pull-up — kept for noise immunity.

## Architectural cut (v1.1): protected cell instead of discrete protection
Dropped DW01A + FS8205 + R4/R5/C4 (−5 parts) by requiring a **protected 18650**. The cell's
internal PCB does over-charge/discharge/over-current cutoff; trip current (~5–10 A) is well above
our ~2.3 A peak. Removing the low-side protection FETs merges `B-` into a single `GND`. Kept the
TPS2121 power MUX (live-USB / no-cell operation) and R12/R13 battery sense (firmware low-battery
alert on the main beam, read against the ATtiny 1.1 V bandgap ref). Board: 56 → 40 parts
(then +R15, a 1 kΩ ST-isolation resistor for clean in-circuit ISP flashing → 41).
For unprotected high-drain cells, re-add the DW01A/FS8205 block (symbols remain in the library).

## Boost inductor L1 — Sunlord MWSA0603S-100MT (LCSC C132141)
At the 0.74 A/700 lm operating point: avg inductor current ~1.65 A, peak ~1.8 A; TPS61500
limit 3.0 A min/3.8 A typ → want Isat ≥ ~4 A (limit before saturation), Irms ≥ ~2.5 A.
- **Sunlord MWSA0603S-100MT** (LCSC C132141, JLCPCB Extended, ~$0.10–0.12): 10 µH, Isat 5.5 A
  (30 % drop)/4.4 A (20 %), Irms 4.5 A @40 °C, DCR ~68 mΩ, **7.0×6.6×2.8 mm** shielded molded.
  No stock KiCad footprint → custom `bikelight:L_Sunlord_MWSA0603S_7.0x6.6mm` (pads 2.35×3.5 mm,
  3.7 mm gap, 6.05 mm pitch, per the MWSA-S datasheet land pattern). 3D model: grab Sunlord/LCSC STEP.
- **Alt (Digikey/Mouser, ready KiCad fp+STEP): Coilcraft XAL7030-103MEC** — 10 µH, Isat 7.7 A,
  DCR 60 mΩ, 7.5×7.5×3.1 mm, ~$1. Coilcraft provides the KiCad symbol/footprint/3D.
- DCR loss at 1.65 A ≈ 0.18 W — sub-50 mΩ isn't worth chasing in this size. (Low-DCR same-size
  upgrade = Coilcraft XGL7030-103; bigger low-DCR LCSC = Sunlord MWSA1004S-100MT 30 mΩ/10×11.5 mm.)
