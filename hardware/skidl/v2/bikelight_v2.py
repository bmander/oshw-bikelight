"""Top-level assembly (v2) — STAGE 2: wire the blocks together.

Creates the frozen interface nets, instantiates every block onto them, adds the
board-edge I/O (battery + LED pigtail connectors, SWIO program pads), and emits
the full board netlist `bikelight_v2.net`.

Per-block placement workflow (STAGE 1): run each blocks/<block>.py to get its own
netlist and place that cluster in KiCad (import with "delete extra" OFF). Then
run THIS file and import bikelight_v2.net to light up the inter-block ratsnest.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skidl_env  # noqa: F401,E402  (performs KiCad lib + tool setup on import)
from skidl import Part, Net, generate_netlist, ERC  # noqa: E402
from blocks.usb_input import usb_input  # noqa: E402
from blocks.charger import charger  # noqa: E402
from blocks.power_mux import power_mux  # noqa: E402
from blocks.mcu import mcu  # noqa: E402
from blocks.booster import booster  # noqa: E402

# --- frozen interface nets (docs/ARCHITECTURE.md) ---
USB_5V, VBAT, VSYS, GND = Net("USB_5V"), Net("VBAT"), Net("VSYS"), Net("GND")
DIM, EN, SRC, PROG = Net("DIM"), Net("EN"), Net("SRC"), Net("PROG")
LEDP, LEDN = Net("LEDP"), Net("LEDN")

# --- blocks ---
usb_input(USB_5V, GND)                       # J1 + CC          (150s)
charger(USB_5V, VBAT, GND)                   # TP4056           (100s)
power_mux(USB_5V, VBAT, VSYS, GND, SRC)      # discrete OR      (200s)
mcu(VSYS, GND, DIM, EN, SRC, PROG)           # CH32V003 + btn   (300s)
booster(VSYS, GND, DIM, EN, LEDP, LEDN)      # FP6291 + dimmer  (400s)

# --- board-edge I/O (off-board pigtails + program pads) ---
CONN2 = "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal"
j_bat = Part("Connector_Generic", "Conn_01x02", ref="J2", footprint=CONN2)
j_bat[1] += VBAT; j_bat[2] += GND            # protected cell pigtail
j_led = Part("Connector_Generic", "Conn_01x02", ref="J3", footprint=CONN2)
j_led[1] += LEDP; j_led[2] += LEDN           # emitter pigtail

TP = "TestPoint:TestPoint_Pad_D1.5mm"
for ref, net in (("TP1", PROG), ("TP2", VSYS), ("TP3", GND)):   # WCH-LinkE: SWIO/VDD/GND
    Part("Connector", "TestPoint", ref=ref, footprint=TP)[1] += net

if __name__ == "__main__":
    ERC()
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "bikelight_v2.net"))
