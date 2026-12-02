# Design

This document captures the architecture and open decisions. It's a living doc.

## Resolved decisions

1. **Brightness:** "full" ≈ **~700 lm** at **~0.74 A** (Rsense **0.27 Ω**), ~4 W at the emitter.
   The chosen XHP50 is efficient (~5.5 V Vf at this current), so 700 lm needs only ~0.74 A —
   the driver runs with big margin (earlier "trim to 600" was based on a wrong Vf assumption).
2. **Power:** onboard USB-C that both **charges the cell and runs the light live** from
   a USB power bank → **load-sharing power path**. As a bonus, the light also works as a
   pure USB lamp with no cell installed.
3. **Driver topology:** **boost into a 2-die series 6 V emitter (~5.5 V at 0.74 A)** — *not* a buck.
   See "Why boost, not buck" below. Brightness via the TPS61500's **analog dimming**: a raw
   ATtiny PWM on EN + a 1 µF cap on DIMC → the chip outputs steady DC current (flicker-free).
4. **One board, many cases:** a single **1S (single-cell-voltage) board** that is
   battery-size-agnostic; the *case* changes to fit different cells for different runtime.
   The board brings the battery out to **pads / a 2-pin connector**, not board-mounted
   clips, so each case carries its own cell bay: the bay is the holder, with spring contacts
   (ordinary 18650 holders are too short for at least some protected cells).
5. **MCU:** **ATtiny85** — runs directly off the system rail (2.7–5.5 V), no LDO.
6. **Mount:** **GoPro-style** printed interface: two fingers on the body, three on a printed
   two-piece handlebar clamp (31.8 / 25.4 / 22.2 mm).
7. **Case:** rear-loading body, sealed head shared by all three cases. See "Mechanical" and
   [`mechanical/README.md`](../mechanical/README.md).

## Why boost, not buck

A single Li-ion (3.0–4.2 V) driving a ~3 V LED leaves a buck with almost no headroom —
it sits in dropout for most of the discharge — and most synchronous buck *LED* drivers
won't even start below ~4.5 V. Buck-boost/SEPIC parts that reach 3 V are all compromised
(bulky, non-solderable, or weak dimming).

Putting **two LED dies in series (~5.5 V at our current)** and using a **boost** fixes it cleanly: the
output is *always* above the 3.0–5.5 V input, so the converter regulates across the
entire battery + USB range with **no sag**. The "2S string" is a single **dual-die
emitter** (e.g. a 6 V-variant high-power white LED), so it stays **one emitter + one
optic** — no penalty to the beam.

> The chosen boost LED drivers in this class are typically **non-synchronous** (one
> external Schottky). We previously chased "synchronous"; at this Vin/current/price the
> commodity parts that deliver the current with analog dimming aren't synchronous, and
> the single Schottky is a trivial cost. Synchronous is no longer a target.

## System block diagram

```
                    ┌───────────────┐
 USB-C 5V ─────┬──▶ │ TP4056 charger │ ──▶ charge ─┐
   (charge +   │    └───────────────┘             │
    live power)│                                   ▼
               │                      Cell(s), in case bay, wired
               │                      to board pads — 18650 / 21700 /
               │                      2×18650 ∥ depending on case
               │                                   │ VBAT (3.0–4.2 V)
               ▼                                   ▼
        ┌──────────────────────────────────────────────┐
        │ TPS2121 priority power MUX (USB priority)      │
        │  USB present → VSYS ≈ 5 V (cell charges via    │
        │                TP4056, isolated from VSYS)     │
        │  USB absent  → VSYS = VBAT (internal ideal     │
        │                diode, 56 mΩ, 4.5 A rated)      │
        └───────────────┬──────────────────────────────┘
                        │ VSYS (3.0–5.25 V)
              ┌─────────┴───────────┐
              ▼                     ▼
   ┌────────────────┐ raw ┌──────────────────────────┐
   │ ATtiny85 MCU    │ PWM │ TPS61500 boost LED driver │ ──▶ 2S LED string
   │ runs off VSYS   │ ──▶ │ PWM on EN + cap on DIMC = │     (one dual-die
   │ 1 PWM pin = dim │ →EN │ steady DC current (no     │      6 V emitter,
   │ AND on/off      │     │ flicker), OVP, 1 inductor │      on 16 mm MCPCB)
   │ button + VBAT   │     └──────────────────────────┘
   │ + VBAT sense    │     I_LED = (0.2 V / Rsense) × PWM-duty
   └────────┬───────┘
            ▲
         button
```

## Battery / case line-up (one board)

All cases present 3.0–4.2 V (1S) to the board; only the cell bay and the parts
around it (body, rear cap, gasket, sled) change; the light head and the mount are shared.

| Case      | Cell             | ~Wh | ~Runtime @ full (~4.5 W) | Notes                   |
|-----------|------------------|-----|--------------------------|-------------------------|
| Compact   | 1× 18650         | ~10 | ~2.2 hr                  | smallest; lower modes last far longer |
| Standard  | 1× 21700         | ~17 | ~3.8 hr                  | journeyman default      |
| Long-run  | 2× 18650 (∥)     | ~20 | ~4.4 hr                  | widest body, same 1S voltage |

All cases now clear the >2 hr-on-full goal. On a 10,000 mAh USB power bank (~37 Wh) any case
runs ~8 hr, or indefinitely while plugged.

## Component choices

| Block       | Part                                             | Why                                              |
|-------------|--------------------------------------------------|--------------------------------------------------|
| Cell        | 1S: 18650 / 21700 / 2×18650∥ (per case)           | All present one cell voltage; user-replaceable   |
| Battery I/F | B+/B− pads or 2-pin JST on board → contacts in the case's cell bay | Decouples one board from many cell sizes         |
| Charge      | TP4056 + USB-C (5.1k CC resistors)                | Canonical single-cell USB charger                |
| Power path  | **TI TPS2121** priority power MUX                  | Single-chip USB-priority ORing, internal ideal diodes, 4.5 A; carries the boost's ~2.3 A low-batt draw |
| Protection  | **In the cell** (protected 18650)                  | Over-discharge/over-current in the cell's PCB — no on-board IC, single ground. (Unprotected-cell variant: re-add DW01A+FS8205.) |
| LED driver  | **TI TPS61500** boost CC LED driver (LOCKED)      | Vin from 2.9 V; analog DIMC pin; programmable OVP; Vout>Vin always |
|             | I_LED set by Rsense: I = 0.200 V / Rsense          | **0.27 Ω → ~0.74 A** (~700 lm); flicker-free DC dimming |
|             | Headroom alt (not used): ADI LT3478 (~$4, DK/Mouser) | only if we ever push back toward 700 lm        |
| LED         | **Cree XHP50.2 6 V** (2 dies in series), 16 mm MCPCB | ~700 lm @ 0.74 A, ~5.5 V Vf; one emitter/optic |
| Optic       | **Carclo 10195** 20 mm medium TIR (~27°) + 10425 holder | road beam; head bore 24.5 mm. Oval option: Carclo 10197 |
| Dimming     | Raw ATtiny PWM → EN pin; 1 µF cap on DIMC          | Chip filters internally → steady DC, no flicker; same pin = on/off |
| MCU         | ATtiny85                                          | Runs off VSYS, Arduino-flashable                  |
| Button      | 6 mm tactile, on top of the board, pressed through a TPU boot in the roof | One-button UI |

> **Power-path history:** the integrated charger+path MCP73871 was evaluated and **rejected**
> — its power path is rated ~2 A (recommended <1 A) and can't carry the boost's ~2.3 A
> low-battery draw. The TPS2121 priority MUX (above) gives the same single-chip robustness at
> 4.5 A. Charging stays on the TP4056; protection is in the **protected cell** (no on-board IC). See `RESEARCH-NOTES.md`.

## Driver lock (TPS61500 at ~0.74 A / ~700 lm)

Datasheet check (TI SLVS893F): I_LED = 0.200 V / Rsense, and the binding limit is the **switch
current limit** (guaranteed min **3.0 A** peak). With the real XHP50 (Vf ~5.5 V, so the string
is ~5.7 V incl. sense — *not* the 6.4 V I first assumed), **700 lm needs only ~0.74 A**. At
Vin = 3.0 V that's ~1.6 A average / ~1.7 A peak inductor current → **~43 % margin** under the
3.0 A floor, holding flat across the whole discharge, with IC dissipation ~0.4–0.5 W. So 700 lm
is comfortable here — the earlier "trim to 600" was an artifact of the wrong Vf assumption. The
cheap, LCSC-orderable TPS61500 is the right part (no need for the ~$4 LT3478). OVP divider trip
(~7.3 V) still sits safely above the ~5.7 V string.

## Thermal note

~4 W continuous at the emitter is real heat but modest. The MCPCB clamps to a **64 × 60 × 3 mm
aluminium heat plate** between the bezel and the body, standing out past both so its rim and faces are
in the wind. At a pessimistic 2.4 W of heat (0.66 A × 5.5 V × 0.65) the hand calculation in the model
gives 9–11 K over the air at riding speed and 40–48 K standing still at full power, so the body and bezel
that touch it want ASA. Nothing steps the brightness down; unmeasured. The TPS61500 (~0.6–0.8 W,
HTSSOP-14 PowerPad) needs thermal vias under the pad and a copper pour. At this power level a
good mechanical heat path is sufficient — the NTC thermal-sensing option was dropped in the
component-reduction pass (PB4 is left as a spare ADC if you want to re-add it later).

## Power-bank auto-off note

Some USB banks shut off below a minimum load current. A headlight draws hundreds of mA on
anything but the lowest mode, so generally a non-issue — worth a line in the build docs
for users running long battery-saver blink modes off a bank.

## Firmware behavior

- Single button.
- **Short press**: cycle Low → Med → High (analog-dim DC levels).
- **Long press**: cycle steady → slow blink → fast blink → "pulse" (be-seen).
- **Press-and-hold from off**: turn on to last level; hold to turn off.
- **Low-battery** (battery-only): step down, then a slow warning blink before cutoff.
  Suppressed when USB present.
- (NTC thermal stepdown removed — see Thermal note; PB4 spare if re-added.)
- Brightness = duty of a raw PWM pin into the driver's EN; the DIMC cap makes it steady DC.
  Holding the PWM low turns the driver fully off (true 1.5 µA shutdown) — same pin.
- Mode persisted to EEPROM; resumes at last level.

Target: <300 lines of readable C; Arduino toolchain or avr-gcc; flashable with a $5 USBasp.

## Mechanical

Modelled in Solvent under [`mechanical/`](../mechanical/README.md), which has the parts, print
orientations, assembly and what to verify first. Nothing has been printed yet.

- Three printed shells: **bezel**, **body** and **rear cap** (three M3 screws), so the cells change from
  the rear without opening the light head.
- The board screws to a printed **sled** (4 × M2) that slides in from the rear and carries the positive
  contacts; the cap carries the negative ones.
- LED MCPCB clamps to the aluminium heat plate (see Thermal note); four M3 through bezel and plate
  into heat-set inserts in the body.
- **Mount:** two GoPro fingers printed on the body; a two-piece clamp with three fingers on the bar.
- **Sealing:** O-ring (AS568-018) at the lens, silicone bead at the joints that stay shut, TPU gasket at the cap,
  TPU boot over the button, TPU plug in the USB-C port. Splash-resistant is the aim, untested.
- Body and bezel in **ASA**; cap, sled and clamp in PETG or ASA; the soft parts in TPU.
- **Three case variants** (Compact/Standard/Long-run) share the board mounting, electronics bay,
  light head and mount; only the battery compartment differs.

## Remaining open decisions

1. **Mechanical, to verify before printing:** the J2/J3 connector height (6.2 mm assumed), the
   Carclo optic stack (12.6 mm holder height, 21.5 mm diameter assumed), and whether a USB-C plug seats fully with
   J1 0.52 mm inside the board edge.
2. **No StVZO sharp-cutoff optic** exists for the big XHP50 emitter; the Carclo 10197 elliptical
   (oval ~45×20°) is the "street" option. A true cutoff would need a 3 V single-die emitter,
   which breaks the 6 V/boost power path — accepted trade-off.

> **Resolved:** LED = **Cree XHP50.2 6 V** at ~0.74 A (~700 lm, Rsense 0.27 Ω); optic = **Carclo
> 10195** (~27°) + 10425 holder; driver = **TPS61500** (now with ~43 % current-limit margin).
> Sealing and light-head size: see Mechanical (24.5 mm bore).

## Bill of materials

See [`BOM.md`](BOM.md).
