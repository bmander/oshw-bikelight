# SPICE verification

Circuit simulations for the sub-blocks that are **all-discrete** — so they can be
simulated with generic device models, with no vendor-IC black boxes. (The FP6291
boost, TP4056 charger, and CH32V003 MCU have no public SPICE models, so their
*behavior* isn't simulatable; those are covered by the structural/spec unit tests
in `../skidl/v2/tests/` instead.)

Run with [ngspice](https://ngspice.sourceforge.io/) (`brew install ngspice`):

```sh
ngspice -b power_mux.cir      # prints the .meas results
ngspice -b ovp_clamp.cir
```

## `power_mux.cir` — discrete USB-priority power MUX

Mirrors `../skidl/v2/blocks/power_mux.py` net-for-net (AO3401 P-FETs + MMBT3904
NPN). Transient run: unplugged → USB plugged @2 ms → unplugged @6 ms, 1.5 A load,
worst-case **full 4.2 V cell**. Verified behaviors:

| Check | Result | |
|-------|--------|--|
| VSYS follows active source | 4.09 V on battery / 4.92 V on USB | ✓ |
| **No battery back-feed on USB** | i(VBAT) = 5 nA (≈0) | ✓✓ |
| **USB priority vs a full cell** | Q2 Vgs ≈ +0.03 V (off), Q1 hard on | ✓✓ |
| SRC (USB-present) logic | 0 V / 2.50 V | ✓ |
| Handover on unplug | clean, both directions | ✓ |

**Low-cell finding:** at a depleted **3.0 V** cell under 1.5 A, VSYS sags to
**2.80 V** — the pass-FET drop (~0.2 V) is below the nominal 3.0 V VSYS floor.
Still within range (FP6291 to 2.6 V, CH32V003 to 2.7 V), but it confirms the
value of **paralleling a 2nd AO3401 per branch** (halves Rds → ~0.1 V back).
Re-check at a low cell by editing `.param vbatt=3.0`.

> Device models are reasonable approximations (AO3401: Vth ≈ −1.4 V, Rds ≈ 60 mΩ
> @Vgs=−4.5 V + explicit body diode; MMBT3904 = standard 2N3904). This is a
> design-**intent** check, not a guaranteed-silicon result.

## `ovp_clamp.cir` — open-LED over-voltage (found a bug)

Modeled the FP6291 CC loop behaviorally (servo VOUT → FB = 0.6 V, capped at the
16 V internal OVP) to test a VOUT→FB clamp on an open-LED fault:

| Case | VOUT | FB | |
|------|------|----|--|
| LED connected (normal) | 6.64 V | 0.600 V | CC regulating, I_LED ≈ 0.69 A ✓ |
| LED open (fault) | **16.0 V** | 0.13 mV | clamp **ineffective** ✗ |

**Finding:** the FB-injection clamp can't work here — the 0.87 Ω sense resistor
loads FB, so a high-value clamp divider only pushes ~µA (→ 0.13 mV) and the loop
never backs off; VOUT runs to the 16 V internal OVP. The clamp was **removed**
from `booster.py`. Open-LED is instead handled by the FP6291's internal 16 V OVP
(hiccup) with parts rated for it (25 V cap, 40 V Schottky, 30 V FET) — nothing is
over-stressed at 16 V. This deck is the record of why.
