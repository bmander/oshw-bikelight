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
from skidl import Net, generate_netlist, ERC  # noqa: E402
from blocks.usb_input import usb_input  # noqa: E402
from blocks.charger import charger  # noqa: E402
from blocks.power_mux import power_mux  # noqa: E402
from blocks.mcu import mcu  # noqa: E402
from blocks.booster import booster  # noqa: E402
from blocks.board_io import board_io  # noqa: E402

def build():
    """Create the frozen interface nets, instantiate every block, return the nets."""
    USB_5V, VBAT, VSYS, GND = Net("USB_5V"), Net("VBAT"), Net("VSYS"), Net("GND")
    DIM, EN, SRC, PROG = Net("DIM"), Net("EN"), Net("SRC"), Net("PROG")
    LEDP, LEDN = Net("LEDP"), Net("LEDN")

    usb_input(USB_5V, GND)                       # J1 + CC          (150s)
    charger(USB_5V, VBAT, GND)                   # TP4056           (100s)
    power_mux(USB_5V, VBAT, VSYS, GND, SRC)      # discrete OR      (200s)
    mcu(VSYS, GND, DIM, EN, SRC, PROG)           # CH32V003 + btn   (300s)
    booster(VSYS, GND, DIM, EN, LEDP, LEDN)      # FP6291 + dimmer  (400s)
    board_io(VBAT, GND, LEDP, LEDN, VSYS, PROG)  # connectors + prog pads
    return locals()


if __name__ == "__main__":
    build()
    ERC()
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "bikelight_v2.net"))
