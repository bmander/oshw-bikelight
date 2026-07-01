"""Integration test — the full v2 assembly (all blocks wired via interface nets)."""
from bikelight_v2 import build
from util import erc_errors


def block_of(ref):
    """Which block a ref belongs to, by its designator range."""
    import re
    n = int(re.sub(r"\D", "", ref) or -1)
    if ref == "J1":
        return "usb"
    if ref in ("J2", "J3", "J4"):
        return "io"
    if 150 <= n <= 159:
        return "usb"
    return {1: "chg", 2: "mux", 3: "mcu", 4: "boost"}.get(n // 100, "io")


def test_part_count():
    nets = build()
    circuit = nets["GND"].circuit
    assert len(circuit.parts) == 34


def test_erc_clean():
    build()
    assert erc_errors() == 0


def test_interface_nets_span_blocks():
    nets = build()

    def blocks_on(net):
        return {block_of(p.part.ref) for p in nets[net].get_pins()}

    assert {"mux", "mcu", "boost"} <= blocks_on("VSYS")   # rail: produced by mux, used by mcu+boost
    assert {"mcu", "boost"} <= blocks_on("DIM")           # MCU PWM -> booster N-FET
    assert {"mcu", "boost"} <= blocks_on("EN")            # MCU -> booster enable
    assert {"mux", "mcu"} <= blocks_on("SRC")             # mux USB-present -> MCU
    assert {"boost", "io"} <= blocks_on("LEDP")           # booster output -> LED connector
    assert {"chg", "mux", "io"} <= blocks_on("VBAT")      # cell <-> charger <-> mux
