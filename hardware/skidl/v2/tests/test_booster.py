"""Unit tests — booster block (FP6291 boost CC + N-FET PWM dimmer + OVP clamp)."""
from skidl import Net
from blocks.booster import booster
from util import nums_on, parts, value, footprint, ohms


def build():
    VSYS, GND, DIM, EN, LEDP, LEDN = (Net(n) for n in ("VSYS", "GND", "DIM", "EN", "LEDP", "LEDN"))
    booster(VSYS, GND, DIM, EN, LEDP, LEDN)
    return VSYS, GND, DIM, EN, LEDP, LEDN


def test_parts():
    _, GND, *_ = build()
    p = parts(GND)
    assert p["U400"].name == "FP6291" and p["Q400"].name == "AO3400A"
    assert {"L400", "D400", "R402"} <= set(p)
    # the ineffective FB-injection OVP clamp was removed (SPICE, ovp_clamp.cir)
    assert "D401" not in p and "R403" not in p and "R404" not in p


def test_power_stage():
    VSYS, GND, DIM, EN, LEDP, LEDN = build()
    p = parts(GND)
    assert nums_on(VSYS, "U400") == {"5"}                 # VCC on VSYS (not VOUT)
    assert p["L400"]["1"].net.name == "VSYS"              # inductor from VSYS
    assert p["L400"]["2"].net is p["U400"]["1"].net       # to LX
    assert p["D400"]["A"].net is p["U400"]["1"].net       # Schottky anode on LX
    assert p["D400"]["K"].net.name == "LEDP"              # cathode on output


def test_dimmer_and_sense():
    VSYS, GND, DIM, EN, LEDP, LEDN = build()
    # series N-FET (1=G,2=S,3=D): LED return -> drain, source -> sense node, gate -> DIM
    assert nums_on(LEDN, "Q400") == {"3"}
    assert nums_on(DIM, "Q400") == {"1"}
    p = parts(GND)
    assert p["Q400"]["2"].net is p["U400"]["3"].net       # FET source == FB node
    # CC sense: I_LED = 0.6 V / Rsense  ->  ~0.69 A
    amps = 0.6 / ohms(value(GND, "R402"))
    assert 0.65 <= amps <= 0.72


def test_safety_nets():
    VSYS, GND, DIM, EN, LEDP, LEDN = build()
    assert value(GND, "R400") == "100k"          # EN pulldown (off at reset)
    assert value(GND, "R401") == "100k"          # gate pulldown (off at reset)
    # open-LED runs to the FP6291 internal 16 V OVP -> output bulk cap must be
    # rated for it: 1210 (>=25 V) part
    assert "1210" in footprint(GND, "C402")
