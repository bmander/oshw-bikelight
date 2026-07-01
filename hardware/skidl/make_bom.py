#!/usr/bin/env python3
"""
Generate a JLCPCB-format assembly BOM from bikelight.net.

    python3 make_bom.py            # writes ../kicad/bikelight/fab/bikelight-bom.csv

Columns: Comment, Designator, Footprint, LCSC Part #.  The LCSC mapping and
Basic/Extended status below are the single source of truth for ordering — see
../../docs/SOURCING.md for the rationale, the Do-Not-Place list, and the ATtiny
stock caveat. Re-verify Basic/Extended + stock on JLCPCB right before ordering.
"""
import os, re, csv

HERE = os.path.dirname(os.path.abspath(__file__))
NET = os.path.join(HERE, "bikelight.net")
OUT = os.path.join(HERE, "../kicad/bikelight/fab/bikelight-bom.csv")

# LCSC by reference designator (ICs, inductor, diode, MCU)
BY_REF = {
    "U4": "C71160",    # TPS61500       Extended
    "U5": "C485916",   # TPS2121        Extended
    "U1": "C16581",    # TP4056         Extended
    "J1": "C165948",   # USB-C          Basic
    "SW1": "C221880",  # PTS645 button  Extended
    "L1": "C132141",   # Sunlord 10uH   Extended
    "U3": "C89852",    # ATtiny85-20SU  Extended, STOCK RISK (see SOURCING.md) — DNP + hand-solder
    "D2": "C8678",     # SS34           Basic
}
# LCSC by value (passives). All 0805 unless the footprint disambiguates.
BY_VAL = {
    "5.1k": "C27834", "1.2k": "C17379", "10k": "C17414", "1M": "C17514",
    "300k": "C17616", "1k": "C17513", "6.8k": "C17772", "30k": "C17621",
    "82k": "C17840", "51k": "C17737", "0.27": "C50842",
    "100n": "C49678", "1u": "C28323", "470n": "C13967", "47n": "C53134",
    "10u": "C13585", "100u": "C394395",
}
# JLCPCB Extended (per-type feeder fee ~$3). Everything else is Basic.
EXTENDED = {
    "C71160", "C485916", "C16581", "C221880", "C132141", "C89852",
    "C17616", "C17840", "C50842", "C394395",  # 300k, 82k, 0.27, 100uF still Extended
}
# Assembled by hand, not by JLC (marked Do Not Place in the assembly step).
DNP = {"U3", "J2", "J3", "J4"}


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
        lcsc = next((BY_REF[r] for r in refs if r in BY_REF), "")
        if not lcsc and not fp.startswith("L_"):
            lcsc = BY_VAL.get(val, "")
        rows.append((val, ",".join(sorted(refs, key=sk)), fp, lcsc))
        if lcsc in EXTENDED:
            ext.add(lcsc)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for r in rows:
            w.writerow(r)

    blank = [f"{v} ({d})" for v, d, fp, l in rows if not l]
    print(f"wrote {OUT}")
    print(f"  {len(rows)} lines, {sum(1 for r in rows if r[3])} with LCSC#")
    print(f"  no LCSC (hand-soldered connectors/pads): {blank}")
    print(f"  Extended feeder-fee types: {len(ext)} (~${len(ext)*3})")
    print(f"  Do-Not-Place for JLC assembly (hand-solder): {sorted(DNP)}")


if __name__ == "__main__":
    main()
