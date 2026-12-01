// The standard case: one protected 21700.  See README.md.
unit mm
use std
use bikelight.light (Light)
use bikelight.motion (Motion)

param bar_d := 31.8mm       // the handlebar where the clamp sits: 31.8, 25.4 or 22.2
checks := 0                // 1 sweeps what moves, too (make check)

light := Light(cell_d: 22mm, cell_l: 77mm, n: 1, bar_d: bar_d)

when checks == 1 {
  moves := Motion(light)
}
