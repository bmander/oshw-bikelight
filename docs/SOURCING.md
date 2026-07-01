# Sourcing notes & known problems

Practical ordering notes for the PCBA (JLCPCB assembly). The canonical part
mapping lives in `../hardware/skidl/make_bom.py`, which regenerates the BOM.
**Basic/Extended status and stock shift constantly — re-verify on JLCPCB right
before you order.** Prices are indicative only.

## ⚠️ Known problems (read before ordering)

1. **ATtiny85 (U3, LCSC C89852) is stock-constrained / often 0.** AVR MCUs have
   recurring shortages. **Mitigation: mark U3 "Do Not Place" for JLC assembly and
   hand-solder it yourself** (SOIC-8 is easy, and you have to flash it anyway).
   This removes both the stock blocker *and* its feeder fee. If you'd rather have
   JLC place it, confirm live stock first, or socket a DIP-8 (`ATtiny85-20P`).
2. **0.27 Ω current-sense resistor (Rsn, C50842) has no Basic option** — sub-ohm
   sense resistors are all Extended. Unavoidable ~$3 feeder fee.
3. **100 µF bulk cap (C13, C394395, 16 V):** do **not** substitute the cheap
   "Basic 100 µF" (6.3 V) — under the 5 V rail its DC-bias derating leaves only
   ~25–35 µF. Keep the 16 V part, or use 2× 22 µF/25 V 0805 (Basic) in parallel.
4. **Basic→Extended drift:** several 0805 resistors JLC once listed as Basic are
   now Extended (e.g. 300 k, 82 k). Re-check at order time.

## Do Not Place (hand-solder these 4)

| Ref | Part | Why hand-soldered |
|-----|------|-------------------|
| U3 | ATtiny85 | stock risk (above); you flash it anyway |
| J2 | battery pigtail (2-pin) | wires to the cell holder |
| J3 | LED pigtail (2-pin) | wires to the emitter MCPCB |
| J4 | Tag-Connect ISP | bare pads — nothing to place |

## Value swaps made to prefer Basic parts (negligible electrical effect)

| Design intent | Ordered value | Why | Effect |
|---------------|---------------|-----|--------|
| 5 kΩ (R21/R23) | **5.1 kΩ** (C27834, Basic) | 5.0 k isn't E24 | divider ratio <1% shift |
| 80 kΩ (R25) | **82 kΩ** (C17840) | 80 k isn't standard | fsw ~1.2 → ~1.17 MHz |
| 6.65 kΩ (R22) | **6.8 kΩ** (C17772, Basic) | dodge feeder fee | CP2 divider <1% shift |
| 49.9 kΩ (R26) | **51 kΩ** (C17737, Basic) | dodge feeder fee | OVP trip 7.36 → 7.5 V |

## Extended parts (feeder fee ~$3 each)

After the swaps and DNP'ing U3, the JLC-placed Extended parts are:
- **ICs (unavoidable):** TPS61500 (C71160), TPS2121 (C485916), TP4056 (C16581),
  PTS645 button (C221880), Sunlord inductor (C132141).
- **Passives:** 300 kΩ (C17616), 82 kΩ (C17840), 0.27 Ω sense (C50842),
  100 µF (C394395).

→ roughly **9 feeder loadings (~$27)** for a prototype. Everything else is Basic.

### Volume-optimization (skip for prototypes — needs re-layout)
- **300 k & 82 k → 0603** (C23024, C23254) are Basic at that size → −$6, but the
  board is all-0805, so this means re-doing two footprints. Only worth it at volume.
- **100 µF → 2× 22 µF/25 V 0805** (C45783, Basic) → −$3, also a layout change.

## Not on the PCBA (source & assemble separately)

The board is only the SMD electronics. Buy and add these yourself:
- **Cree XHP50.2 6 V emitter** on a 16 mm MCPCB (wires to J3).
- **Carclo 10195 optic + 10425 holder.**
- **Protected 18650 cell + holder** (wires to J2). Protected — the board has no
  protection IC.

## Fab files
Regenerate anytime from the routed board:
- Gerbers/drill/CPL: `kicad-cli pcb export {gerbers,drill,pos}` (see the session notes).
- BOM: `python3 hardware/skidl/make_bom.py`.
Outputs land in `hardware/kicad/bikelight/fab/` (git-ignored — regenerable).
