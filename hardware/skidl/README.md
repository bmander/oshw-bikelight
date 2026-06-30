# SKiDL source (machine-readable schematic)

`bikelight.py` describes the **entire board in code** (SKiDL) — every part, footprint,
and net mirrors [`../SCHEMATIC.md`](../SCHEMATIC.md). Running it emits a KiCad netlist
you import into the PCB editor for layout. This is an alternative to (and cross-check of)
the hand-drawn schematic, and the canonical source for variants/regeneration.

## Setup (one time)
```sh
python3 -m venv .venv
.venv/bin/python -m pip install skidl
```

## Generate the netlist
```sh
.venv/bin/python bikelight.py      # writes bikelight.net
```
The script points `KICAD*_SYMBOL_DIR` at the macOS KiCad install
(`/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols`) so stock symbols
resolve; the 5 custom parts load from `../symbols/bikelight.kicad_sym`.

## Import into a PCB
In the KiCad **PCB Editor**: *File → Import → Netlist…* → select `bikelight.net` →
Update PCB. All footprints come in with the ratsnest; then place & route. (Add the
`bikelight` footprint library first — see `../symbols/README.md`.)

## Verification status
Last run: **0 errors**, 35 nets, 169 nodes, **no dangling nets**. The only intentionally
unconnected pins are USB-C `D+/D-/SBU1/SBU2` and DW01A `TD` (no-connects).

## Notes
- Net names match the schematic: `VBUS`, `VBAT`, `B-`, `GND`, `VSYS`, `VLED+`, `VLED-`,
  `PWM`, `USB_S`, etc.
- "Missing tag" warnings on run are cosmetic (parts built in the `R()`/`C()` helpers share
  a source line); reference designators are all assigned explicitly, so the netlist is correct.
- Built/verified against **KiCad 10** stock libraries. KiCad-10 names used here that differ
  from older guides: `Connector:USB_C_Receptacle_USB2.0_16P`, `MCU_Microchip_ATtiny:ATtiny85-20S`,
  `Connector_Generic:Conn_01x02` / `Conn_02x03_Odd_Even`.
- `L1` footprint is a placeholder (`Inductor_SMD:L_12x12mm`) — set it when the real 10 µH
  / ≥3.6 A inductor is chosen.
- `.venv/` is git-ignored; regenerate it with the setup step.
