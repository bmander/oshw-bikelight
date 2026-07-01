"""Unit tests — power MUX block (discrete USB-priority OR)."""
from skidl import Net
from blocks.power_mux import power_mux
from util import nums_on, parts, value


def build():
    USB, VBAT, VSYS, GND, SRC = (Net(n) for n in ("USB_5V", "VBAT", "VSYS", "GND", "SRC"))
    power_mux(USB, VBAT, VSYS, GND, SRC)
    return USB, VBAT, VSYS, GND, SRC


def test_parts():
    *_, GND, _ = build()
    p = parts(GND)
    assert {"Q200", "Q201", "Q202"} <= set(p)
    assert p["Q200"].name == "AO3401A" and p["Q202"].name == "MMBT3904"


def test_passfet_orientation():
    # AO3401A pins 1=G, 2=S, 3=D. Source MUST be on VSYS (body diode blocks VSYS->source,
    # so USB can't back-charge the cell through the mux).
    USB, VBAT, VSYS, GND, SRC = build()
    assert nums_on(USB, "Q200") == {"3"}    # USB FET drain on USB
    assert nums_on(VSYS, "Q200") == {"2"}   # source on VSYS
    assert nums_on(VBAT, "Q201") == {"3"}   # batt FET drain on VBAT
    assert nums_on(VSYS, "Q201") == {"2"}   # source on VSYS


def test_usb_priority_network():
    USB, VBAT, VSYS, GND, SRC = build()
    assert nums_on(GND, "Q202") == {"2"}                 # NPN emitter -> GND
    p = parts(GND)
    assert p["Q202"]["3"].net is p["Q200"]["1"].net      # NPN collector -> USB-FET gate
    assert value(GND, "R202") == "1k"                    # batt-FET gate pull toward USB
    assert value(GND, "R203") == "100k"                  # batt-FET gate pulldown


def test_src_divider():
    USB, VBAT, VSYS, GND, SRC = build()
    # equal 100k/100k divider off USB -> valid logic high, capped ~2.5 V
    assert value(GND, "R204") == "100k" and value(GND, "R205") == "100k"
    assert nums_on(SRC, "R204") and nums_on(SRC, "R205")
