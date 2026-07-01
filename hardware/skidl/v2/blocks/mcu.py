"""MCU block (v2) — WCH CH32V003J4M6 (SOP-8, RISC-V) + button.

Interface:  VSYS (power in) -> VDD; GND.  Drives DIM (PWM) + EN to the booster;
reads SRC (USB-present).  PROG = SWIO single-wire program pad.
Low-battery sensing needs NO external parts: on battery VSYS≈VBAT, so firmware
uses the CH32V003 PVD (programmable voltage detector on VDD) to flag low battery.
Button uses the MCU's internal pull-up (no external R). PA2 spare.
Pin map (SOP-8): 1=PD6 SRC, 2=VSS, 3=PA2 spare, 4=VDD, 5=PC1 EN, 6=PC2 BTN,
7=PC4/T1CH4 DIM, 8=PD1/SWIO PROG.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skidl_env import BIKELIGHT, C  # noqa: E402
from skidl import Part, Net, generate_netlist  # noqa: E402

MCU_FP = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
BTN_FP = "Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92"


def mcu(VSYS, GND, DIM, EN, SRC, PROG):
    """CH32V003 MCU + button onto the given interface nets."""
    u = Part(BIKELIGHT, "CH32V003J4M6", ref="U300", footprint=MCU_FP)
    VSYS += u["4"]                          # VDD
    GND += u["2"]                           # VSS
    SRC += u["1"]                           # PD6  <- USB-present
    DIM += u["7"]                           # PC4/T1CH4 -> booster PWM
    EN += u["5"]                            # PC1 -> booster enable
    PROG += u["8"]                          # PD1/SWIO program pad
    u["3"].do_erc = False                   # PA2 spare

    BTN = Net("BTN")                        # internal: button, MCU internal pull-up
    u["6"] += BTN                           # PC2 (EXTI/wake)
    sw = Part("Switch", "SW_Push", ref="SW1", footprint=BTN_FP)
    sw[1] += BTN; sw[2] += GND

    C("C300", "100n")[1, 2] += VSYS, GND    # VDD decoupling (pins 4-2)
    return u


if __name__ == "__main__":
    VSYS, GND, DIM, EN, SRC, PROG = (Net(n) for n in ("VSYS", "GND", "DIM", "EN", "SRC", "PROG"))
    mcu(VSYS, GND, DIM, EN, SRC, PROG)
    generate_netlist(file_=os.path.join(os.path.dirname(__file__), "mcu.net"))
