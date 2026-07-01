"""Booster block (v2) — FP6291 boost constant-current LED driver.

Interface:  VSYS (in) + EN (on/off) + DIM (PWM) -> constant-current LEDP/LEDN.
- CC: sense R on FB (FB=0.6V -> I_LED = 0.6/Rsense ~= 0.69 A ~ 700 lm).
- Dimming: series AO3400A N-FET in the LED return, gate = DIM (PWM). Boost runs
  steady while the FET chops -> flicker-free, no soft-start limit.
- Open-LED OVP: FP6291 internal OVP is 16 V (won't protect a 6 V design), so a
  VOUT->FB clamp (R403/R404 + D401) holds VOUT ~8-9 V on a disconnected LED.
- OC pin left floating -> full internal 2.5 A limit (headroom over ~1.9 A peak).
Output cap is >=25 V for the OVP excursion. See ../../../docs/ARCHITECTURE.md.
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
    R("R402", "0.87", R2512)[1, 2] += FB, GND        # sense: 0.6V/0.87 ~= 0.69 A

    # open-LED over-voltage clamp: VOUT high -> pull FB up -> regulate VOUT ~8-9 V
    tap = Net("OVP")
    R("R403", "91k")[1, 2] += LEDP, tap
    R("R404", "11k")[1, 2] += tap, GND
    dc = Part("Device", "D_Schottky_Small", ref="D401", footprint="Diode_SMD:D_SOD-323")
    dc["A"] += tap; dc["K"] += FB
    return u


if __name__ == "__main__":
    VSYS, GND, DIM, EN, LEDP, LEDN = (Net(n) for n in ("VSYS", "GND", "DIM", "EN", "LEDP", "LEDN"))
    booster(VSYS, GND, DIM, EN, LEDP, LEDN)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "booster.net"))
