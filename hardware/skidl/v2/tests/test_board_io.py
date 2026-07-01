"""Unit tests — board I/O block (edge connectors + Tag-Connect prog pads)."""
from skidl import Net
from blocks.board_io import board_io
from util import nums_on, parts, footprint


def build():
    VBAT, GND, LEDP, LEDN, VSYS, PROG = (Net(n) for n in ("VBAT", "GND", "LEDP", "LEDN", "VSYS", "PROG"))
    board_io(VBAT, GND, LEDP, LEDN, VSYS, PROG)
    return VBAT, GND, LEDP, LEDN, VSYS, PROG


def test_parts_and_footprints():
    _, GND, *_ = build()
    assert set(parts(GND)) == {"J2", "J3", "J4"}
    assert "JST_PA" in footprint(GND, "J2")       # 3 A battery connector
    assert "JST_PH" in footprint(GND, "J3")       # LED connector
    assert "Tag-Connect" in footprint(GND, "J4")  # SWIO program pads


def test_connector_nets():
    VBAT, GND, LEDP, LEDN, VSYS, PROG = build()
    assert nums_on(VBAT, "J2") and nums_on(GND, "J2")     # battery pigtail
    assert nums_on(LEDP, "J3") and nums_on(LEDN, "J3")    # LED pigtail


def test_prog_pad_mapping():
    VBAT, GND, LEDP, LEDN, VSYS, PROG = build()
    # WCH-LinkE mapping: pad 1 = VDD/VSYS, pad 2 = SWIO/PROG, pad 3 = GND
    assert nums_on(VSYS, "J4") == {"1"}
    assert nums_on(PROG, "J4") == {"2"}
    assert "3" in nums_on(GND, "J4")
