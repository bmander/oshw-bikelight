"""Unit tests — MCU block (CH32V003 + button)."""
from skidl import Net
from blocks.mcu import mcu
from util import nums_on, parts, value


def build():
    VSYS, GND, DIM, EN, SRC, PROG = (Net(n) for n in ("VSYS", "GND", "DIM", "EN", "SRC", "PROG"))
    mcu(VSYS, GND, DIM, EN, SRC, PROG)
    return VSYS, GND, DIM, EN, SRC, PROG


def test_parts():
    _, GND, *_ = build()
    p = parts(GND)
    assert set(p) == {"U300", "SW1", "C300"}
    assert p["U300"].name == "CH32V003J4M6"


def test_power_and_pinmap():
    VSYS, GND, DIM, EN, SRC, PROG = build()
    assert nums_on(VSYS, "U300") == {"4"}     # VDD
    assert "2" in nums_on(GND, "U300")        # VSS
    assert nums_on(DIM, "U300") == {"7"}      # PC4/TIM1_CH4
    assert nums_on(EN, "U300") == {"5"}       # PC1
    assert nums_on(SRC, "U300") == {"1"}      # PD6
    assert nums_on(PROG, "U300") == {"8"}     # PD1/SWIO


def test_button():
    _, GND, *_ = build()
    p = parts(GND)
    # button between PC2 (pin 6, internal pull-up) and GND
    assert p["U300"]["6"].net is p["SW1"]["1"].net
    assert p["SW1"]["2"].net.name == "GND"


def test_decoupling():
    VSYS, GND, *_ = build()
    assert value(GND, "C300") == "100n"
    assert nums_on(VSYS, "C300") and nums_on(GND, "C300")
