# SPICE verification

Circuit simulations for the sub-blocks that are **all-discrete** — so they can be
simulated with generic device models, with no vendor-IC black boxes. (The FP6291
boost, TP4056 charger, and CH32V003 MCU have no public SPICE models, so their
*behavior* isn't simulatable; those are covered by the structural/spec unit tests
in `../skidl/v2/tests/` instead.)

Run with [ngspice](https://ngspice.sourceforge.io/) (`brew install ngspice`):

```sh
ngspice -b power_mux.cir      # prints the .meas results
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
