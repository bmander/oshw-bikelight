"""Unit tests — USB input block (USB-C + CC)."""
from skidl import Net
from blocks.usb_input import usb_input
from util import nums_on, parts, value


def build():
    USB, GND = Net("USB_5V"), Net("GND")
    usb_input(USB, GND)
    return USB, GND


def test_parts():
    _, GND = build()
    assert set(parts(GND)) == {"J1", "R150", "R151"}


def test_power_pins():
    USB, GND = build()
    assert {"A4", "A9", "B4", "B9"} <= nums_on(USB, "J1")     # VBUS
    assert {"A1", "A12", "B1", "B12", "SH"} <= nums_on(GND, "J1")  # GND + shield


def test_cc_pulldowns():
    USB, GND = build()
    # 5.1k sinks on CC1/CC2 present the correct USB-C default-current advertisement
    assert value(GND, "R150") == "5.1k"
    assert value(GND, "R151") == "5.1k"
    assert nums_on(GND, "R150") == {"2"} and nums_on(GND, "R151") == {"2"}
