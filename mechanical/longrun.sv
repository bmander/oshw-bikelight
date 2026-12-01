// The long-run case: two protected 18650s in parallel.  See README.md.
unit mm
use std
use bikelight.light (Light)
use bikelight.motion (Motion)

param bar_d := 31.8mm       // the handlebar where the clamp sits: 31.8, 25.4 or 22.2
checks := 0                // 1 sweeps what moves, too (make check)

light := Light(cell_d: 19mm, cell_l: 71mm, n: 2, bar_d: bar_d)

when checks == 1 {
  moves := Motion(light)
}
