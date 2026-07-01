"""Shared SKiDL setup for the v2 (manufacturability) block modules.

Import this FIRST in every block file (it sets the KiCad library env + tool
before `skidl` is used) and pull the helpers/paths you need from it.

Interface nets (the frozen contract, see ../../docs/ARCHITECTURE.md):
    USB_5V  VBAT  VSYS  GND  DIM  EN  SRC  BTN  LEDP  LEDN
Ref-designator ranges by block:  charger 100s · MUX 200s · MCU 300s · booster 400s.
"""
import os

_SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
for _v in ("KICAD9_SYMBOL_DIR", "KICAD8_SYMBOL_DIR", "KICAD7_SYMBOL_DIR", "KICAD_SYMBOL_DIR"):
    os.environ[_v] = _SYM

from skidl import Part, Net, generate_netlist, set_default_tool, KICAD9  # noqa: E402

set_default_tool(KICAD9)

HERE = os.path.dirname(os.path.abspath(__file__))
BIKELIGHT = os.path.abspath(os.path.join(HERE, "../../symbols/bikelight.kicad_sym"))

# footprint shorthands
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
R2512 = "Resistor_SMD:R_2512_6332Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"


def R(ref, val, fp=R0805):
    return Part("Device", "R", ref=ref, value=val, footprint=fp)


def C(ref, val, fp=C0805):
    return Part("Device", "C", ref=ref, value=val, footprint=fp)


def emit(nets, filename):
    """Standalone-run helper: generate a per-block netlist next to the block file."""
    generate_netlist(file_=filename)
