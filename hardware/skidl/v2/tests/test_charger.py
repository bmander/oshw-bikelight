"""Unit tests — charger block (TP4056)."""
from skidl import Net
from blocks.charger import charger
from util import nums_on, parts, value, ohms


def build():
    USB, VBAT, GND = Net("USB_5V"), Net("VBAT"), Net("GND")
    charger(USB, VBAT, GND)
    return USB, VBAT, GND


def test_parts():
    _, _, GND = build()
    p = parts(GND)
    assert set(p) == {"U100", "R100", "C100", "C101"}
    assert p["U100"].name == "TP4056"


def test_contract():
    USB, VBAT, GND = build()
    assert nums_on(USB, "U100") == {"4", "8"}       # VCC, CE (enabled)
    assert nums_on(VBAT, "U100") == {"5"}           # BAT
    assert {"1", "3", "9"} <= nums_on(GND, "U100")  # TEMP->GND, GND, EP
    assert nums_on(VBAT, "C101") == {"1"}           # BAT bulk cap


def test_charge_current():
    _, _, GND = build()
    # TP4056: I_charge = 1200 / Rprog(ohms); target ~1 A
    amps = 1200.0 / ohms(value(GND, "R100"))
    assert 0.9 <= amps <= 1.1
