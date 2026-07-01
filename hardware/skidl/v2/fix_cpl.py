#!/usr/bin/env python3
"""Turn a KiCad position export into a JLCPCB-ready CPL.

    python3 fix_cpl.py <kicad-pos.csv> <out-jlc-cpl.csv>

Does three things KiCad's raw export doesn't:
  1. reformat columns to JLC: Designator, Mid X, Mid Y, Layer, Rotation
  2. drop non-placed parts (Tag-Connect prog pads, mounting holes, fiducials)
  3. apply per-package ROTATION OFFSETS (KiCad's footprint 0-deg reference differs
     from JLC's LCSC-library reference, so parts otherwise come in rotated)

ROT_OFFSETS are the KiCad->JLC corrections. The confident ones are calibrated to
the observed preview (SOICs came in 90 off, SOT-23 transistors 180 off, J2 180
off). VERIFY the rest in JLC's 3D preview and tune the table; report any package
still wrong and adjust its offset here.
"""
import csv, re, sys

# footprint-name regex -> degrees to ADD to the KiCad rotation for JLC
ROT_OFFSETS = [
    (r"^SOIC-8",              -90),   # ICs were sideways
    (r"^SOT-23-6",              0),   # FP6291 - VERIFY
    (r"^SOT-23$",             180),   # 3-pin transistors were backwards
    (r"^D_SMA",                 0),   # VERIFY cathode band
    (r"^SW_SPST",               0),   # VERIFY
    (r"USB_C_Receptacle_HRO",   0),   # VERIFY (also check it sits on its pads)
    (r"^JST_PA",              180),   # J2 was backwards (custom fp)
    (r"^JST_PH",                0),   # VERIFY
    (r"^L_",                    0),
    (r"^R_",                    0),
    (r"^C_",                    0),
]
DROP = [r"Tag-Connect", r"MountingHole", r"Fiducial"]


def offset(pkg):
    for pat, deg in ROT_OFFSETS:
        if re.search(pat, pkg):
            return deg
    return 0


def main(src, out):
    rows, applied = [], {}
    for r in csv.DictReader(open(src)):
        pkg = r["Package"]
        if any(re.search(d, pkg) for d in DROP):
            continue
        off = offset(pkg)
        rot = (float(r["Rot"]) + off) % 360
        rows.append([r["Ref"], r["PosX"], r["PosY"], r["Side"].capitalize(), f"{rot:.4f}"])
        if off:
            applied.setdefault(off, set()).add(pkg.split("_")[0])
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows(rows)
    print(f"wrote {out}: {len(rows)} placed parts")
    for off, pkgs in sorted(applied.items()):
        print(f"  +{off} deg applied to: {', '.join(sorted(pkgs))}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
