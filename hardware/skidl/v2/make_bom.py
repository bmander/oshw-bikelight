#!/usr/bin/env python3
"""
Generate the JLCPCB assembly BOM for the v2 board from bikelight_v2.net.

    python3 make_bom.py     # -> ../kicad/bikelight/fab/bikelight_v2-bom.csv

LCSC map + Basic/Extended status below is the single source of truth for
ordering. Re-verify Basic/Extended + stock on JLCPCB right before ordering
(especially the Extended items). J4 (Tag-Connect) is bare pads -> Do Not Place.
"""
import os, re, csv

HERE = os.path.dirname(os.path.abspath(__file__))
NET = os.path.join(HERE, "bikelight_v2.net")
OUT = os.path.join(HERE, "../../kicad/bikelight/fab/bikelight_v2-bom.csv")

# LCSC by reference (ICs, connectors, inductor, diode, transistors, MCU, button)
BY_REF = {
    "U100": "C382139",   # TP4056            Extended
    "J1":   "C165948",   # USB-C             Basic
    "U300": "C5346354",  # CH32V003J4M6      Extended
    "U400": "C18701",    # FP6291            Extended
    "Q200": "C15127", "Q201": "C15127",      # AO3401A           Basic
    "Q202": "C20526",    # MMBT3904          Basic
    "Q400": "C20917",    # AO3400A           Basic
    "D400": "C8678",     # SS34              Basic
    "L400": "C206284",   # Sunltech SLW4030S4R7MST 4.7uH  Extended
    "SW1":  "C221880",   # PTS645 button     Extended
    "J2":   "C495198",   # JST-PA SM02B-PASS-TB  Extended
    "J3":   "C295747",   # JST-PH S2B-PH-SM4-TB  Extended
    # J4 = Tag-Connect bare pads -> Do Not Place (no LCSC)
}
# LCSC by (value, footprint-substring) for passives ('22u' collides 1206/1210)
BY_VAL = {
    ("5.1k", "R_"): "C27834", ("1.2k", "R_"): "C17379", ("10k", "R_"): "C17414",
    ("1k", "R_"): "C17513", ("100k", "R_"): "C149504", ("0.91", "R_"): "C5448631",
    ("100n", "C_"): "C49678", ("10u", "C_1206"): "C13585",
    ("22u", "C_1206"): "C12891", ("22u", "C_1210"): "C52306",
}
EXTENDED = {"C382139", "C5346354", "C18701", "C206284", "C221880",
            "C495198", "C295747", "C5448631", "C52306"}
DNP = {"J4"}


def lcsc(refs, val, fp):
    for r in refs:
        if r in BY_REF:
            return BY_REF[r]
    for (v, fpsub), part in BY_VAL.items():
        if v == val and fpsub in fp:
            return part
    return ""


def main():
    net = open(NET).read()
    comps = {}
    for c in re.split(r"\(comp\b", net[net.index("(components"):net.index("(nets")]):
        ref = re.search(r'\(ref "([^"]+)"\)', c)
        val = re.search(r'\(value "([^"]+)"\)', c)
        fp = re.search(r'\(footprint "([^"]+)"\)', c)
        if ref and val and fp:
            comps[ref.group(1)] = (val.group(1), fp.group(1).split(":")[-1])

    groups = {}
    for ref, (val, fp) in comps.items():
        groups.setdefault((val, fp), []).append(ref)

    def sk(r):
        m = re.match(r"([A-Za-z_]+)(\d+)?", r)
        return (m.group(1), int(m.group(2) or 0))

    rows, ext = [], set()
    for (val, fp), refs in sorted(groups.items(), key=lambda kv: kv[0][0]):
        if set(refs) <= DNP:
            continue  # Tag-Connect: not placed
        part = lcsc(refs, val, fp)
        rows.append((val, ",".join(sorted(refs, key=sk)), fp, part))
        if part in EXTENDED:
            ext.add(part)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for r in rows:
            w.writerow(r)

    blank = [f"{v}({d})" for v, d, fp, l in rows if not l]
    print(f"wrote {OUT}")
    print(f"  {len(rows)} BOM lines, {sum(1 for r in rows if r[3])} with LCSC#")
    print(f"  missing LCSC#: {blank or 'NONE'}")
    print(f"  Extended (feeder-fee) types: {len(ext)} (~${len(ext)*3})")
    print(f"  Do-Not-Place: {sorted(DNP)}")


if __name__ == "__main__":
    main()
