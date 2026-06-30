# oshw-bikelight

An open-source bicycle headlight that nobody should *have* to buy — it's just a
composition of commodity parts. Everything is meant to be sourced from common
distributors, the PCB ordered from any fab (PCBWay, JLCPCB, OSH Park, etc.), the
case and mount printed on any FDM printer, and the firmware flashed with hobbyist
tools.

## Goals

- **100% commodity components.** No custom silicon, no obscure single-source parts.
  Every line item should have multiple interchangeable sources.
- **Fab-agnostic PCB.** 2-layer, generous design rules, no fine-pitch BGA — anything
  a $5 prototype order can build, hand- or reflow-solderable.
- **Print-and-go mechanics.** FDM-printable case + handlebar mount, no supports
  required where avoidable, standard M-series hardware only.
- **Dead-simple firmware.** A few brightness levels and blink patterns, one button,
  flashable over a common programmer. Readable by a beginner.
- **Safe.** Proper Li-ion charging and protection; thermally honest about LED drive.

## Non-goals (v1)

- Not a 2000-lumen race light. Targeting a practical commuter beam.
- No app, Bluetooth, GPS, or "smart" features.
- No waterproof-to-depth rating — just sensible weather resistance.

## Repository layout

| Path          | Contents                                              |
|---------------|-------------------------------------------------------|
| `docs/`       | Design rationale, BOM, build & flashing instructions  |
| `hardware/`   | KiCad project (schematic + PCB), fab outputs          |
| `firmware/`   | MCU source, build instructions                        |
| `mechanical/` | 3D source (CAD) and exported STL/STEP for case + mount |

## Status

🌱 **Planning.** See [`docs/DESIGN.md`](docs/DESIGN.md) for the current architecture
and open decisions.

## Licensing (intended)

- Hardware (schematic/PCB/CAD): **CERN-OHL-S v2**
- Firmware: **MIT**
- Documentation: **CC-BY-SA 4.0**
