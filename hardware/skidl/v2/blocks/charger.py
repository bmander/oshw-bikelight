"""Charger block (v2) — TP4056 single-cell linear charger.

Interface:  USB_5V (in) -> charges VBAT (~1 A).  GND common.
Parts: TP4056 (LCSC C382139, ESOP-8) + PROG resistor + bulk caps. Deep-stock,
cheap; see ../../../docs/ARCHITECTURE.md and SOURCING.md.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skidl_env import BIKELIGHT, R, C, C1206  # noqa: E402
from skidl import Part, Net, generate_netlist  # noqa: E402

TP4056_FP = "Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm"


def charger(USB_5V, VBAT, GND):
    """Build the TP4056 charger onto the given interface nets."""
    u = Part(BIKELIGHT, "TP4056", ref="U100", footprint=TP4056_FP)
    USB_5V += u["4"], u["8"]            # VCC, CE (always enabled)
    GND += u["3"], u["9"], u["1"]       # GND, EP(thermal), TEMP->GND (disable NTC)
    VBAT += u["5"]                      # BAT
    rprog = R("R100", "1.2k")           # I = 1200/R -> ~1 A
    u["2"] += rprog[1]; rprog[2] += GND
    C("C100", "10u", C1206)[1, 2] += USB_5V, GND   # VCC bulk
    C("C101", "10u", C1206)[1, 2] += VBAT, GND     # BAT bulk
    u["6"].do_erc = False; u["7"].do_erc = False   # STDBY/CHRG status unused
    return u


if __name__ == "__main__":
    USB_5V, VBAT, GND = Net("USB_5V"), Net("VBAT"), Net("GND")
    charger(USB_5V, VBAT, GND)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "charger.net"))
