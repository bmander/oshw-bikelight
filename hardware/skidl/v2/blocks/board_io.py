"""Board-edge I/O block (v2) — the non-circuit parts.

Off-board pigtail connectors + programming pads; no active circuitry, just the
board's edge interface:
- J2  battery pigtail   (VBAT / GND)  -> protected cell.  JST-PA SM02B-PASS-TB
      (LCSC C495198, SMD, 3 A, keyed) for battery-current margin (~1.65 A peak).
      Cable: PAP-02V-S (C161863) + SPHD-001T-P0.5 (C246755).
- J3  LED pigtail       (LEDP / LEDN) -> emitter.  JST-PH S2B-PH-SM4-TB
      (LCSC C295747, SMD, 2 A, stock KiCad fp).  Cable: PHR-2 + SPH-002T.
- J4  Tag-Connect TC2030 program pads -> WCH-LinkE (SWIO 1-wire)
      pad 1 = VDD/VSYS, pad 2 = SWIO/PROG, pad 3 = GND (pads 4-6 unused).
Both housings are keyed (no reverse); add silk +/- and standard wire colors.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skidl_env  # noqa: F401,E402  (KiCad lib + tool setup)
from skidl import Part, Net, generate_netlist  # noqa: E402

PA2 = "bikelight:JST_PA_SM02B-PASS-TB_1x02-1MP_P2.00mm_Horizontal"   # battery (3 A, custom fp)
PH2 = "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal"  # LED (2 A, stock fp)
TC2030 = "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical"


def board_io(VBAT, GND, LEDP, LEDN, VSYS, PROG):
    """Edge connectors + Tag-Connect program pads onto the given interface nets."""
    j_bat = Part("Connector_Generic", "Conn_01x02", ref="J2", footprint=PA2)
    j_bat[1] += VBAT; j_bat[2] += GND            # protected cell (JST-PA, 3 A)
    j_led = Part("Connector_Generic", "Conn_01x02", ref="J3", footprint=PH2)
    j_led[1] += LEDP; j_led[2] += LEDN           # emitter (JST-PH)
    j_prog = Part("Connector_Generic", "Conn_02x03_Odd_Even", ref="J4", footprint=TC2030)
    j_prog[1] += VSYS                            # pad 1: VDD (programmer power/ref)
    j_prog[2] += PROG                            # pad 2: SWIO (PD1, 1-wire)
    j_prog[3] += GND                             # pad 3: GND
    for p in (4, 5, 6):                          # unused Tag-Connect pads
        j_prog[p].do_erc = False


if __name__ == "__main__":
    VBAT, GND, LEDP, LEDN, VSYS, PROG = (Net(n) for n in ("VBAT", "GND", "LEDP", "LEDN", "VSYS", "PROG"))
    board_io(VBAT, GND, LEDP, LEDN, VSYS, PROG)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "board_io.net"))
