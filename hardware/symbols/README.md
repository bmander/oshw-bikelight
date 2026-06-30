# Custom KiCad symbols

`bikelight.kicad_sym` holds the five parts that aren't in KiCad's standard libraries:
**TPS61500, TPS2121, TP4056, DW01A, FS8205A**. Everything else uses stock library symbols.

The latter three are simple black-box symbols (rectangle + labeled pins, sensible ERC types) —
their footprints are standard KiCad parts, assigned in each symbol's Footprint field:
- **TP4056** → `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm` (closest stock; EP→GND. The real
  die pad is ~2.7×2.0 mm vs the 2.29×3.0 land — fine, but draw a custom EP for pixel-exact.)
- **DW01A** → `Package_TO_SOT_SMD:SOT-23-6`
- **FS8205A** → `Package_TO_SOT_SMD:SOT-23-6` (D1/D2 are the internal common drain)
Verify the exact LCSC variant pin labels for DW01A/FS8205 before fab (clone parts occasionally swap labels).

## Add to your project
KiCad → Preferences → Manage Symbol Libraries → add `bikelight.kicad_sym` (Project tab).

## Symbols

### TPS61500 (boost LED driver, HTSSOP-14)
- Pins 1–15 per datasheet SLVS893F §5 (pad = pin 15, "EP"). Left = VIN/EN/FB/OVP/FREQ;
  right = SW,SW/COMP/SS/DIMC; bottom = AGND/PGND×3/EP.
- **Footprint:** pre-set to `Package_SO:Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.155x3.255mm_ThermalVias` (stock KiCad 10).
  Verify it matches the TI PWP package before fab.

### TPS2121 (priority power MUX, VQFN-HR-12 / RUX)
- Pins 1–12 per datasheet SLVSEA3F §6 (**no thermal pad** — RUX HotRod, GND is pin 12). IN1/IN2/PR1/CP2/OV1/OV2 left;
  OUT/OUT/ST/ILIM/SS right; GND/EP bottom.
- **Footprint: ✅ built** — `../footprints/bikelight.pretty/TPS2121_RUX0012A_VQFN-HR-12.kicad_mod`,
  from TI drawing RUX0012A / SLVSEA3F p.39. Symbol's Footprint field is set to
  `bikelight:TPS2121_RUX0012A_VQFN-HR-12`. Note: this HotRod package has **no center thermal pad**
  — just 12 perimeter lands. Optionally add via-in-pad on the 4 large OUT/IN lands (at x=±0.40,
  y=±0.35) to inner planes for current/heat; see the footprint `descr`.

## Footprint library
`../footprints/bikelight.pretty` holds the custom footprints:
- `TPS2121_RUX0012A_VQFN-HR-12` — the power-MUX HotRod package.
- `L_Sunlord_MWSA0603S_7.0x6.6mm` — the L1 boost inductor (Sunlord MWSA0603S-100MT, no stock fp).

Add it as a footprint library nicknamed **`bikelight`** (Preferences → Manage Footprint Libraries →
Project tab) so the symbol/component footprint fields resolve. (Neither custom footprint ships a 3D
model; grab the vendor STEP if you want them rendered — purely cosmetic.)

## Notes
- Symbols are electrical/logical only (rectangular body, sensible pin types for ERC). Pin
  positions are for readability, not a package outline.
- Duplicated-function pins (SW×2, PGND×3, OUT×2) are drawn as separate pins on the same net —
  wire them all.
