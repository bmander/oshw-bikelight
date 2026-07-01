"""Booster block (v2) — FP6291 boost constant-current LED driver.

Interface:  VSYS (in) + EN (on/off) + DIM (PWM) -> constant-current LEDP/LEDN.
- CC: sense R on FB (FB=0.6V -> I_LED = 0.6/0.91 ~= 0.66 A ~ 660 lm; 0.87 not stocked in 2512).
- Dimming: series AO3400A N-FET in the LED return, gate = DIM (PWM). Boost runs
  steady while the FET chops -> flicker-free, no soft-start limit.
- Open-LED: rely on the FP6291's internal 16 V OVP (hiccup). A VOUT->FB clamp was
  tried and REMOVED - SPICE (../../../hardware/spice/ovp_clamp.cir) showed it's
  ineffective: the 0.87 ohm sense R loads FB, so a high-value clamp divider can't
  raise FB. Instead we rate parts for the 16 V excursion: output cap >=25 V,
  Schottky 40 V, N-FET 30 V. Nothing is over-stressed at 16 V.
- OC pin left floating -> full internal 2.5 A limit (headroom over ~1.9 A peak).
See ../../../docs/ARCHITECTURE.md.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skidl_env import BIKELIGHT, R, C, C1206, C1210, R2512, SOT23  # noqa: E402
from skidl import Part, Net, generate_netlist  # noqa: E402

FP6291_FP = "Package_TO_SOT_SMD:SOT-23-6"


def booster(VSYS, GND, DIM, EN, LEDP, LEDN):
    """FP6291 boost CC driver + N-FET PWM dimmer onto the given interface nets.
    LEDP = boost output / LED anode; LEDN = LED return into the sense FET."""
    u = Part(BIKELIGHT, "FP6291", ref="U400", footprint=FP6291_FP)
    VSYS += u["5"]           # VCC (do NOT tie VOUT here)
    GND += u["2"]
    EN += u["4"]
    u["6"].do_erc = False    # OC floating -> 2.5 A internal limit

    # boost power stage: VSYS -> L -> LX -> Schottky -> LEDP(=VOUT)
    LX = Net("LX")
    Part("Device", "L", ref="L400", value="4.7u",
         footprint="Inductor_SMD:L_Sunlord_SWPA4030S")[1, 2] += VSYS, LX
    u["1"] += LX
    d = Part("Device", "D_Schottky", ref="D400", footprint="Diode_SMD:D_SMA")  # SS34
    d["A"] += LX; d["K"] += LEDP

    C("C400", "22u", C1206)[1, 2] += VSYS, GND       # input bulk
    C("C401", "100n")[1, 2] += VSYS, GND
    C("C402", "22u", C1210)[1, 2] += LEDP, GND       # output bulk (>=25 V part)
    C("C403", "100n")[1, 2] += LEDP, GND

    R("R400", "100k")[1, 2] += EN, GND               # EN pulldown -> off at reset

    # series N-FET PWM dimmer + CC sense
    FB = Net("FB")
    q = Part("Transistor_FET", "AO3400A", ref="Q400", footprint=SOT23)
    q["D"] += LEDN; q["S"] += FB; q["G"] += DIM      # LED return -> FET -> sense node
    u["3"] += FB
    R("R401", "100k")[1, 2] += DIM, GND              # gate pulldown -> off at reset
    R("R402", "0.91", R2512)[1, 2] += FB, GND        # sense: 0.6V/0.91 ~= 0.66 A (0.87 not stocked in 2512)
    # open-LED handled by the FP6291 internal 16 V OVP + >=16 V-rated parts (see docstring)
    return u


if __name__ == "__main__":
    VSYS, GND, DIM, EN, LEDP, LEDN = (Net(n) for n in ("VSYS", "GND", "DIM", "EN", "LEDP", "LEDN"))
    booster(VSYS, GND, DIM, EN, LEDP, LEDN)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "booster.net"))
