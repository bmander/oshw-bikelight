"""USB input block (v2) — USB-C receptacle, power + CC only.

Interface:  provides USB_5V / GND.  D+/D-/SBU unused (power-only sink).
Part: HRO TYPE-C-31-M-12 (LCSC C165948, JLCPCB Basic) + 2x 5.1k CC pulldowns.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skidl_env import R  # noqa: E402
from skidl import Part, Net, generate_netlist  # noqa: E402

USBC_FP = "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12"


def usb_input(USB_5V, GND):
    """USB-C connector + CC pulldowns onto the given interface nets."""
    j = Part("Connector", "USB_C_Receptacle_USB2.0_16P", ref="J1", footprint=USBC_FP)
    USB_5V += j["A4"], j["A9"], j["B4"], j["B9"]
    GND += j["A1"], j["A12"], j["B1"], j["B12"], j["SH"]
    r1 = R("R150", "5.1k"); j["A5"] += r1[1]; r1[2] += GND   # CC1 sink
    r2 = R("R151", "5.1k"); j["B5"] += r2[1]; r2[2] += GND   # CC2 sink
    for p in ("A6", "A7", "A8", "B6", "B7", "B8"):           # D+/D-/SBU unused
        j[p].do_erc = False
    return j


if __name__ == "__main__":
    USB_5V, GND = Net("USB_5V"), Net("GND")
    usb_input(USB_5V, GND)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "usb_input.net"))
