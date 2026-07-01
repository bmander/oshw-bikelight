# Architecture & interface contract (manufacturability rebuild)

**Central constraint (drives every decision below):** the board must be
**quick, cheap, and reliable to have manufactured**.

**Reality check from the parts research:** JLCPCB "Basic" is essentially
**impossible for any IC** — the Basic/Preferred library is passives, transistors,
and discretes only. Every MCU / charger / boost-driver is *Extended*. But the
Extended feeder fee is only a **one-time ~$1.50–3 per distinct part type**
(negligible at quantity), so it was never the real cost. The achievable, real
target is therefore:

- **Deep stock / no shortage** (the ATtiny85's actual sin was 0 stock — hard-avoid).
- **Cheap** parts + assembly.
- **No hand-soldering** — every part SMD and machine-placeable, *including connectors*.
- **Minimize the number of distinct Extended types** (each = one small feeder fee);
  use Basic parts everywhere they exist (passives, the MUX FETs, Schottky, caps).

The v1 design (ATtiny85 + TPS61500 + TPS2121 + TP4056) failed this: the MCU went
into shortage and ~10 parts were Extended. The v2 palette (below) drops that to
**~5 deep-stock Extended types**, cuts IC cost ~3×, and has no shortages. We got
there **interface-first**: freeze the contract, then re-solve each block independently.

## Blocks
1. **Protection** — inside the protected cell (off-board). Presents `VBAT`.
2. **Charger** — `USB_5V` → charges `VBAT`.
3. **Power MUX** — `max(USB_5V, VBAT)` with USB priority → `VSYS`. Enables cell-less
   (run from a USB pack with no cell) and live-USB operation.
4. **Microcontroller** — powered from `VSYS`; UI (`BTN`), sensing (`VBAT`, `SRC`),
   control (`DIM` → booster), programming (`PROG`).
5. **Booster** — `VSYS` + `DIM` → constant-current LED drive.
6. **Light** — 6 V dual-die emitter + optic (off-board).

```
[USB-C] ─5V─┬─────────────┐
            ▼             ▼
        [Charger] ─VBAT─▶ [Protected cell]
            │                 │
            └─5V─▶ [Power MUX] ◀ VBAT
                       │ VSYS
              ┌────────┴────────┐
              ▼                 ▼
        [Microcontroller] ─DIM─▶ [Booster] ─LED─▶ [Light]
              ▲ BTN, VBAT, SRC, PROG
```

## Interface contract (FROZEN — blocks must honor these)

| Signal | Between | Type | Value |
|--------|---------|------|-------|
| `USB_5V` / `GND` | USB-C → Charger, MUX | power | 4.5–5.5 V, ≥2 A (CC = 5.1 k sink) |
| `VBAT` / `GND` | Cell ↔ Charger ↔ MUX ↔ MCU-sense | power | **2.5–4.2 V**, single protected Li-ion, ≤2.5 A |
| `VSYS` / `GND` | MUX → MCU, Booster | power rail | **3.0–5.5 V**, ≥2.5 A |
| `DIM` | MCU → Booster | logic PWM | 0↔VSYS logic, **1–40 kHz, duty = brightness, held-low >10 ms = off** |
| `SRC` | MUX → MCU | logic in | high = running on USB (suppress low-batt warning) |
| `BTN` | Button → MCU | logic in | active-low, internal pull-up |
| `LEDDRV+` / `LEDDRV-` | Booster → Light | CC output | **I ≈ 0.7 A** (~700 lm), Vf ~5.5–6.5 V (2S), off-board via connector |
| `PROG` | External → MCU | per-MCU | bare SMD test pads |

Because the interfaces are fixed, any block can be swapped for a more
manufacturable implementation without touching its neighbors.

## v2 parts palette (selected — research-verified 2026-06-30)

| Block | v1 (problem) | v2 pick | LCSC | JLC class | ~$ | Stock |
|-------|--------------|---------|------|-----------|----|-------|
| **MCU** | ATtiny85 (shortage) | **CH32V003J4M6** (SOP-8, RISC-V, 3.0–5.5 V, no LDO) | C5346354 | Extended | 0.22 | 14.8k |
| **Charger** | TP4056 (fine) | **TP4056** (deep-stock line item) | C382139 | Extended | 0.12 | 51k |
| **Power MUX** | TPS2121 (Extended) | **AO3401A ×2 + MMBT3904** discrete OR (USB-priority) | C15127, C20526 | **Basic** | 0.16–0.30 | 650k |
| **Booster** | TPS61500 (Ext, shallow) | **FP6291** boost + 0.6 V-FB sense-R CC (2.5 A prog. limit → holds 0.7 A) | C18701 | Extended | 0.14 | 16k |
| — inductor | | 4.7 µH / Isat 2.9 A | C206284 | Extended | 0.04 | 6k |
| — rectifier | | SS34 Schottky | C8678 | **Basic** | 0.03 | 3.3M |
| — sense R | | **0.91 Ω** 2512 1 W (0.6 V/0.91 → 0.66 A; 0.87 not stocked) | C5448631 | Extended | — | — |
| **Dimming** | (internal to TPS61500) | **series N-FET PWM**: AO3400A in the LED return, gate = DIM; boost runs steady (flicker-free, no soft-start limit) | C700857 | **Basic** | ~0.02 | huge |
| — open-LED | | rely on FP6291 internal 16 V OVP (hiccup) + ≥16 V-rated parts (25 V cap, 40 V Schottky, 30 V FET) | — | — | — | — |
| **Connectors** | THT + Tag-Connect | SMD, JLC-placeable (TBD) | — | — | — | — |
| **Protection** | (in cell) | unchanged — protected cell | — | — | — | — |

**Distinct Extended types: ~5** (CH32V003, TP4056, FP6291, inductor, sense R) — each a
one-time feeder fee; everything else Basic. No shortages. IC cost ~3× lower than v1.

## Decisions locked
- **MCU = CH32V003** — needs a **WCH-LinkE (~$5, one-time tool)**; firmware gets a small
  RISC-V rewrite (`ch32v003fun`). Pin budget (SOP-8, 6 GPIO): DIM-PWM, EN, BTN, VBAT-ADC,
  SRC, + SWIO(prog) — fits, tight; TSSOP-20 variant is same price if more IO wanted.
- **Dimming = series N-FET PWM** — an AO3400A (Basic) in the LED return chops the current,
  gate driven by `DIM`; the boost runs steady so there's no soft-start/flicker limit. `EN`
  turns the driver fully off. (FB-injection was dropped: the 0.6 V sense node is too
  low-impedance to dim from a GPIO without a buffer.)
- **Open-LED protection = FP6291 internal 16 V OVP** (hiccup) with parts rated for it
  (output cap ≥25 V, Schottky 40 V, N-FET 30 V). An external VOUT→FB clamp was tried and
  **removed** — SPICE (`hardware/spice/ovp_clamp.cir`) proved it ineffective: the 0.87 Ω
  sense resistor loads FB, so a high-value clamp divider can only push ~µA and VOUT still
  runs to 16 V. Nothing is over-stressed at 16 V, so the internal OVP is a sufficient backstop.
- **Battery sense = CH32V003 PVD** (no external parts): on battery VSYS≈VBAT, so firmware
  watches VDD via the programmable voltage detector. Sidesteps the ratiometric-ADC problem.
- **Booster brightness = ~0.66 A / ~660 lm** (Rsense 0.91 Ω — nearest stocked 2512; FP6291 2.5 A limit).

## Modular SKiDL structure (`hardware/skidl/v2/`)
Each block is a function taking only interface nets, in `blocks/<block>.py`, runnable
standalone to emit its own `<block>.net`; `bikelight_v2.py` wires them all and emits the
full `bikelight_v2.net` (39 parts, ERC-clean). Ref ranges: charger 100s · USB 150s ·
MUX 200s · MCU 300s · booster 400s. New symbols added to `symbols/bikelight.kicad_sym`:
`CH32V003J4M6`, `FP6291`.

## Remaining open items
- **MUX:** copper pour under the AO3401A (or parallel a 2nd per branch) for 2.5 A thermal.
  SPICE-verified (`hardware/spice/power_mux.cir`): USB priority holds vs a full 4.2 V cell,
  battery is isolated on USB (~5 nA back-feed), clean handover. **Low-cell finding:** at a
  depleted 3.0 V cell under 1.5 A the pass-FET drop (~0.2 V) sags **VSYS to ~2.80 V** — below
  the nominal 3.0 V floor but still within FP6291 (2.6 V) / CH32V003 (2.7 V) range. Paralleling
  the FETs recovers ~0.1 V; treat `VSYS ≥ 3.0 V` as nominal (drops to ~2.8 V at end-of-charge).
- **Connectors:** J2/J3 are SMD JST-PH placeholders — confirm the final JLC-placeable part.
- **Booster:** the 0.91 Ω sense R dissipates ~0.4 W (2512/1 W is fine); verify on the bench.
- **Firmware:** rewrite the one-button logic for CH32V003 (RISC-V, `ch32v003fun`) —
  `DIM` PWM on PC4/TIM1_CH4, `EN` on PC1, button on PC2, low-batt via PVD.

Status: interfaces frozen; all 5 blocks built as modular SKiDL + assembled (v2 netlist
ERC-clean). Next: KiCad layout (per-block placement → full-netlist wiring) + firmware.
The v1 design is preserved in git history (through `88d6c9c`).
