#!/usr/bin/env python
"""
oshw-bikelight — full board described in SKiDL.

This is the machine-readable source of the schematic: every part, footprint, and
net mirrors hardware/SCHEMATIC.md. Run it to emit a KiCad netlist (bikelight.net)
that you import into the PCB editor for layout.

    .venv/bin/python bikelight.py        # writes bikelight.net (+ runs ERC)

Net names match the hand-drawn schematic: VBUS, VBAT, GND, VSYS,
VLEDP/VLEDN (= VLED+/VLED-), PWM, USB_S, etc. (Protected cell → single ground, no B-.)
"""
import os

SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
for _v in ("KICAD9_SYMBOL_DIR", "KICAD8_SYMBOL_DIR", "KICAD7_SYMBOL_DIR", "KICAD_SYMBOL_DIR"):
    os.environ[_v] = SYM

from skidl import Part, Net, generate_netlist, set_default_tool, KICAD9, ERC

set_default_tool(KICAD9)

HERE = os.path.dirname(os.path.abspath(__file__))
BIKELIGHT = os.path.join(HERE, "../symbols/bikelight.kicad_sym")  # our 5 custom symbols

# ---- footprint shorthands ---------------------------------------------------
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
SOT236 = "Package_TO_SOT_SMD:SOT-23-6"

# ---- nets -------------------------------------------------------------------
VBUS, VBAT, GND, VSYS = Net("VBUS"), Net("VBAT"), Net("GND"), Net("VSYS")
SW, VLEDP, VLEDN = Net("SW"), Net("VLED+"), Net("VLED-")
PWM, USB_S, VBAT_S, BTN, RST = (Net(n) for n in ("PWM", "USB_S", "VBAT_S", "BTN", "RST"))
PR1N, CP2N, OVP_MID = Net("PR1"), Net("CP2"), Net("OVP_DIV")

def R(ref, val, fp=R0805):
    return Part("Device", "R", ref=ref, value=val, footprint=fp)
def C(ref, val, fp=C0805):
    return Part("Device", "C", ref=ref, value=val, footprint=fp)

# ===========================================================================
# Block 1 — USB-C input, charging  (protection is in the cell — use a PROTECTED 18650)
# ===========================================================================
J1 = Part("Connector", "USB_C_Receptacle_USB2.0_16P", ref="J1",
          footprint="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12")
VBUS += J1["A4"], J1["A9"], J1["B4"], J1["B9"]
GND += J1["A1"], J1["A12"], J1["B1"], J1["B12"], J1["SH"]
R1, R2 = R("R1", "5.1k"), R("R2", "5.1k")
J1["A5"] += R1[1]; R1[2] += GND          # CC1 pulldown
J1["B5"] += R2[1]; R2[2] += GND          # CC2 pulldown
for p in ("A6", "A7", "A8", "B6", "B7", "B8"):   # D+/D-/SBU unused
    J1[p].do_erc = False

U1 = Part(BIKELIGHT, "TP4056", ref="U1",
          footprint="Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.29x3mm")
VBUS += U1["4"], U1["8"]                  # VCC, CE
GND += U1["1"], U1["3"], U1["9"]          # TEMP->GND, GND, EP
VBAT += U1["5"]                           # BAT
R3 = R("R3", "1.2k"); U1["2"] += R3[1]; R3[2] += GND   # PROG -> ~1A
C("C7", "10u", C1206)[1, 2] += VBUS, GND  # VCC bulk (keep local to TP4056)
C("C8", "10u", C1206)[1, 2] += VBAT, GND  # BAT bulk (cell isolated by FETs)
U1["6"].do_erc = False; U1["7"].do_erc = False   # STDBY/CHRG status outputs unused (LEDs removed)

# Protected 18650 lives in the case holder — its internal protection PCB does the
# over-charge/discharge/current cutoff, so no discrete DW01A/FS8205. Single ground.
J2 = Part("Connector_Generic", "Conn_01x02", ref="J2",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical")
J2[1] += VBAT; J2[2] += GND              # protected cell +/- (cell- = GND)

# ===========================================================================
# Block 2 — TPS2121 priority power MUX (VBUS/VBAT -> VSYS)
# ===========================================================================
U5 = Part(BIKELIGHT, "TPS2121", ref="U5", footprint="bikelight:TPS2121_RUX0012A_VQFN-HR-12")
VBUS += U5["7"]                           # IN1
VBAT += U5["2"]                           # IN2
VSYS += U5["1"], U5["8"]                  # OUT (both pins)
GND += U5["4"], U5["5"], U5["12"]   # OV2, OV1, GND (RUX HotRod has no thermal pad)
# ST -> PB1 through a series R so an ISP programmer can override ST on PB1/MISO
# (PB1 doubles as MISO; without this, ST sinking low fights the programmer during flashing).
Rst = R("R15", "1k"); U5["9"] += Rst[1]; Rst[2] += USB_S
C("C9", "1u")[1, 2] += VBUS, GND
C("C10", "10u", C1206)[1, 2] += VBUS, GND     # IN1 + cable-inductance bulk
C("C11", "1u")[1, 2] += VBAT, GND             # IN2
C("C12", "1u")[1, 2] += VSYS, GND
C("C13", "100u", C1210)[1, 2] += VSYS, GND    # OUT switchover hold-up
# PR1 divider off VBUS, CP2 divider off VBAT (USB priority)
Rp1a, Rp1b = R("R20", "5.1k"), R("R21", "5.1k")  # 5.1k (E24/Basic) ~ the 5k design value
VBUS += Rp1a[1]; Rp1a[2] += PR1N; U5["6"] += PR1N; PR1N += Rp1b[1]; Rp1b[2] += GND
Rc2a, Rc2b = R("R22", "6.8k"), R("R23", "5.1k")  # 6.8k (Basic) ~ 6.65k; 5.1k ~ 5k
VBAT += Rc2a[1]; Rc2a[2] += CP2N; U5["3"] += CP2N; CP2N += Rc2b[1]; Rc2b[2] += GND
Rilim = R("R24", "30k"); U5["10"] += Rilim[1]; Rilim[2] += GND
C("C15", "100n")[1, 2] += U5["11"], GND       # SS

# ===========================================================================
# Block 3 — TPS61500 boost LED driver (VSYS -> ~700 lm)
# ===========================================================================
U4 = Part(BIKELIGHT, "TPS61500", ref="U4",
          footprint="Package_SO:Texas_HTSSOP-14-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.155x3.255mm_ThermalVias")
VSYS += U4["3"]                           # VIN
GND += U4["7"], U4["12"], U4["13"], U4["14"], U4["15"]   # AGND, PGND x3, EP
SW += U4["1"], U4["2"]                    # SW (both)
VLEDN += U4["9"]                          # FB = top of Rsense
PWM += U4["4"]                            # EN <- ATtiny PB0
L1 = Part("Device", "L", ref="L1", value="10u",  # Sunlord MWSA0603S-100MT, LCSC C132141 (Coilcraft XAL7030-103MEC = DK/Mouser alt)
          footprint="bikelight:L_Sunlord_MWSA0603S_7.0x6.6mm")
VSYS += L1[1]; L1[2] += SW
D2 = Part("Device", "D_Schottky", ref="D2", value="SS34", footprint="Diode_SMD:D_SMA")
SW += D2["A"]; D2["K"] += VLEDP           # catch diode SW -> VLED+
C("C5", "10u", C1206)[1, 2] += VSYS, GND  # VIN bulk (one ceramic suffices)
C("C16", "10u", C1206)[1, 2] += VLEDP, GND   # VOUT
Rsn = R("Rsn", "0.27", R1206); VLEDN += Rsn[1]; Rsn[2] += GND   # sense -> 0.74A
Rfreq = R("R25", "82k"); U4["10"] += Rfreq[1]; Rfreq[2] += GND  # 82k (E12) ~ 80k -> fsw ~1.17MHz
C("C17", "470n")[1, 2] += U4["8"], GND    # COMP
C("C18", "47n")[1, 2] += U4["5"], GND     # SS
C("C19", "1u")[1, 2] += U4["6"], GND      # DIMC
Rov1, Rov2 = R("R26", "51k"), R("R27", "10k")  # 51k (Basic) ~ 49.9k -> OVP trip ~7.5V
VLEDP += Rov1[1]; Rov1[2] += OVP_MID; U4["11"] += OVP_MID; OVP_MID += Rov2[1]; Rov2[2] += GND

J3 = Part("Connector_Generic", "Conn_01x02", ref="J3",
          footprint="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical")
J3[1] += VLEDP; J3[2] += VLEDN            # to XHP50 star

# ===========================================================================
# Block 4 — ATtiny85 MCU + UI + sensing
# ===========================================================================
U3 = Part("MCU_Microchip_ATtiny", "ATtiny85-20S", ref="U3",
          footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm")
VSYS += U3["8"]; GND += U3["4"]
PWM += U3["5"]                            # PB0 (OC0A) -> EN
USB_S += U3["6"]                          # PB1 <- TPS2121 ST
BTN += U3["7"]                            # PB2 button
VBAT_S += U3["2"]                         # PB3 ADC
U3["3"].do_erc = False                    # PB4 spare (NTC removed)
RST += U3["1"]                            # PB5 / RESET
C("C1", "100n")[1, 2] += VSYS, GND        # MCU decoupling (single 100n; bulk on VSYS elsewhere)
SW1 = Part("Switch", "SW_Push", ref="SW1", footprint="Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92")
BTN += SW1[1]; SW1[2] += GND              # pull-up = ATtiny internal (PB2), no external R
R11 = R("R11", "10k"); VSYS += R11[1]; R11[2] += RST       # reset pullup (noise immunity)
R12, R13 = R("R12", "1M"), R("R13", "300k")
VBAT += R12[1]; R12[2] += VBAT_S; VBAT_S += R13[1]; R13[2] += GND

# AVR ISP as bare Tag-Connect pads (no connector populated): 1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RST, 6 GND
J4 = Part("Connector_Generic", "Conn_02x03_Odd_Even", ref="J4",
          footprint="Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical")
USB_S += J4[1]; VSYS += J4[2]; BTN += J4[3]; PWM += J4[4]; RST += J4[5]; GND += J4[6]

# ===========================================================================
generate_netlist(file_=os.path.join(HERE, "bikelight.net"))
