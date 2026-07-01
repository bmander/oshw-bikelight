"""Power MUX block (v2) — discrete USB-priority ideal-diode OR.

Interface:  USB_5V, VBAT (in) -> VSYS (out, = active source).  SRC (out, high=USB).
All-Basic: 2x AO3401A P-FET (C15127) + MMBT3904 NPN (C20526) + Basic resistors.
USB priority is enforced by the NPN (holds even against a full 4.2 V cell); the
P-FET body diodes (source=VSYS) block VSYS->source, so USB can't back-charge the
cell through the mux. NOTE: put a copper pour under both P-FETs (SOT-23 thermal);
parallel a 2nd AO3401A per branch if you want extra margin at 2.5 A.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skidl_env import R, C, C1206, SOT23  # noqa: E402
from skidl import Part, Net, generate_netlist  # noqa: E402

PMOS = ("Transistor_FET", "AO3401A")
NPN = ("Transistor_BJT", "MMBT3904")


def power_mux(USB_5V, VBAT, VSYS, GND, SRC):
    """Discrete USB-priority power mux onto the given interface nets."""
    q_usb = Part(*PMOS, ref="Q200", footprint=SOT23)   # USB pass-FET
    q_bat = Part(*PMOS, ref="Q201", footprint=SOT23)   # battery pass-FET
    q_pri = Part(*NPN, ref="Q202", footprint=SOT23)    # USB-priority NPN

    # pass FETs: source = VSYS (body diode conducts source->drain? no: anode=drain,
    # cathode=source -> conducts DRAIN->VSYS, blocks VSYS->drain). So no back-feed.
    USB_5V += q_usb["D"]; VSYS += q_usb["S"]
    VBAT += q_bat["D"]; VSYS += q_bat["S"]

    GND += q_pri["E"]
    q_pri["C"] += q_usb["G"]                                   # NPN pulls USB-FET gate low when USB present
    R("R200", "10k")[1, 2] += USB_5V, q_pri["B"]              # base drive (and base-low when USB=0)
    R("R201", "100k")[1, 2] += VSYS, q_usb["G"]              # USB-FET gate pull-up -> off when NPN off
    R("R202", "1k")[1, 2] += USB_5V, q_bat["G"]              # batt-FET gate high when USB present -> off
    R("R203", "100k")[1, 2] += q_bat["G"], GND              # batt-FET gate pull-down -> on when USB absent

    R("R204", "100k")[1, 2] += USB_5V, SRC                   # SRC divider (high = USB)
    R("R205", "100k")[1, 2] += SRC, GND
    C("C200", "22u", C1206)[1, 2] += VSYS, GND               # VSYS bulk / handover hold-up
    return q_usb, q_bat, q_pri


if __name__ == "__main__":
    USB_5V, VBAT, VSYS, GND, SRC = (Net(n) for n in ("USB_5V", "VBAT", "VSYS", "GND", "SRC"))
    power_mux(USB_5V, VBAT, VSYS, GND, SRC)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "power_mux.net"))
