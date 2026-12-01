# Case and handlebar mount

Written in [Solvent](https://github.com/bmander/geomsolver) (`solventc` **v0.1.42**). The `.sv` files
are the source; `export/` and `renders/` are generated from them.

![compact](renders/compact_front.png)
![section](renders/compact_section_side.png)

| Case | Document | Cell (largest that fits) | Body, w × h × l (mm, without fingers and lobe) |
|---|---|---|---|
| Compact | `compact.sv` | 1 × protected 18650, 19 × 71 | 34 × 41 × 90 |
| Standard | `standard.sv` | 1 × protected 21700, 22 × 77 | 37 × 44 × 94 |
| Long-run | `longrun.sv` | 2 × protected 18650 in parallel | 54 × 43 × 90 |

```sh
make check      # judge every claim of every case, and the swept ones (--set checks=1)
make export     # STL per printed part, STEP per assembly, STEP of the heat plate
make renders    # PNGs of every case and part, in renders/ (make -j4 is quicker)
solventc --set bar_d=25.4mm compact.sv      # another handlebar (31.8 is the default)
```

`bikelight/dims.sv` holds the numbers the parts share, and the claims that hold of them whatever the cell;
`light.sv` derives a whole light from a cell's size and count; `vendor.sv` is the room the bought parts
take; `motion.sv` sweeps the tilt (±25°) and the sled's way out. The board's numbers come from `hardware/kicad/bikelight/bikelight.kicad_pcb`.

## Parts

| Part | Qty | Make | Print |
|---|---|---|---|
| `body` | 1 | **ASA** | standing on its front face, no supports |
| `bezel` | 1 | **ASA** | lip down |
| `cap`, `sled` | 1 each | PETG or ASA | cap outside-face down; sled standing on its front tab, with a brim |
| `upper`, `lower` | 1 each | PETG or ASA | on the split face |
| `gasket`, `boot`, `plug` | 1 each | TPU | gasket and boot flat; `plug` flange down |
| `heat_plate` | 1 | 3 mm aluminium, 64 × 60 | cut or sawn flat, five holes |

Hardware: 7 M3 heat-set inserts (4 mm hole, up to 5.5 long); 7 M3 × 10 (4 head, 3 cap);
4 M3 × 16 + nuts (bar clamp); 1 M5 × 20 + nut (pivot); 4 M2 × 6 (board, self-threading);
1 O-ring AS568-018; a pair of 12 × 12 mm spring/plate battery contacts per cell; thermal paste;
neutral-cure silicone.

## Assembly

1. Melt the inserts in: four in the front face, three in the rear.
2. Stick the boot's flange up under the roof with silicone, stem through the hole, the body upside
   down. Its flange is the diaphragm that seals the button.
3. Star on the plate with thermal paste, optic in its holder on the star, LED wires through the
   plate and the front wall. O-ring in the bezel, bezel over, four M3 × 10. Run silicone round
   the wire hole between plate and body, and between bezel and plate.
4. Contacts in the sled (+) and the cap (−), leads to J2. **Check polarity at J2.** Board on the
   sled, four M2.
5. Feed the LED lead out of the rear with enough slack to plug J3, then slide the sled in from the
   rear.
6. Cell in from the rear, + first; gasket; cap. The cells change here without disturbing the board.

**Long-run case:** join the two cells only at the same voltage. Cells at different charge push a large current
into one another.

## Choices made here

- **The seam is at the rear.** DESIGN.md had bezel and body as two shells; the cells then have to come
  out past the LED. A rear cap leaves the light head shared by all three cases, and its joints
  shut for good. The cap also makes a third printed shell.
- **No cell holder.** At least one vendor says protected cells do not fit its ordinary 77.5 mm 18650 holder, and this
  board requires protected cells, so the bay is the holder, with contacts in the sled and cap.
- **Sealing** (an open decision in DESIGN.md): O-ring at the lens, silicone at the joints that stay shut, TPU gasket
  at the cap, TPU boot and plug. Aimed at splash, untested.
- **The heat plate stands out past the body.** LED heat (pessimistically 2.4 W) leaves by it. The model claims a
  plate 11 K over the air at worst when riding and 48 K standing still at full power. That rules PLA out and makes
  ASA the choice for the parts that touch it.

## Verify before printing

- **J2 and J3 height** (`jst_h`, 6.2) is an estimate, not a datasheet figure.
- **Optic stack** (`holder_h`, 12.6; `holder_d`, 21.5) comes from distributor listings of the Carclo
  10425, not its drawing. The O-ring only has about ±0.15 mm of range round it: measure yours and set it.
- **J1 is 0.52 mm inside the board's edge**, so a plug's moulding meets the board before it seats fully. The wall opening
  passes a full-size 12.35 × 6.5 moulding, so the case adds nothing to this. Test a cable on a bare board.
- **The spring's travel**: 5 mm is left for it with the longest cell, 8 with a 68 mm 18650.
- Thermal and strength figures are hand calculations stated as claims, not measurements or FEA. Swept
  claims are judged at sampled poses.
- Nothing has been printed yet.
