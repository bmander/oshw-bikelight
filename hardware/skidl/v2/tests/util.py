"""Test helpers for the v2 block modules.

Importing this puts the v2 dir on sys.path (so `blocks.*` and `bikelight_v2`
import) and performs the KiCad-lib + SKiDL tool setup via skidl_env.
"""
import os, sys

_V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _V2 not in sys.path:
    sys.path.insert(0, _V2)

import skidl_env  # noqa: F401,E402  (KiCad lib + tool setup)
import skidl  # noqa: E402
from skidl import Net, ERC  # noqa: F401,E402


def nums_on(net, ref):
    """Set of pin numbers of part `ref` that are connected to `net`."""
    return {str(p.num) for p in net.get_pins() if p.part.ref == ref}


def refs_on(net):
    """Set of (ref, pin) tuples connected to `net`."""
    return {(p.part.ref, str(p.num)) for p in net.get_pins()}


def parts(net):
    """{ref: Part} for the whole circuit `net` belongs to."""
    return {p.ref: p for p in net.circuit.parts}


def value(net, ref):
    return str(parts(net)[ref].value)


def footprint(net, ref):
    return str(parts(net)[ref].footprint)


def ohms(s):
    """Parse a resistor value string ('1.2k', '100k', '0.87', '1M') to ohms."""
    s = str(s).strip().replace("Ω", "").replace("R", ".")
    mult = 1.0
    for suf, m in (("k", 1e3), ("K", 1e3), ("M", 1e6), ("m", 1e-3)):
        if s.endswith(suf):
            s, mult = s[:-1], m
            break
    return float(s) * mult


def erc_errors():
    """Run ERC on the current circuit and return the error count."""
    skidl.erc_logger.error.count = 0
    ERC()
    return skidl.erc_logger.error.count
