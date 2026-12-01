// What moves: the light tilting on its mount, and the board and sled coming out of the rear.  Each
// is swept and claimed clear, so it is judged over the motion and not only where it stands.
unit mm
use std
use std.motion (spins, slides)

component Motion(light: group) {
  tilt := frame
  tilt spins(1) light.body.pivot
  body_at := light.body.body at tilt
  plate_at := light.plate.body at tilt
  claim over tilt in (-25deg, 25deg) {
    body_at clear(0.05mm) light.upper.body
    body_at clear(1mm) light.lower.body
    body_at clear(1mm) light.bar.body
    plate_at clear(5mm) light.bar.body
  }

  // 100 mm out along y in one turn
  pull := frame
  pull slides(100mm) std.y
  board_at := light.board.body at pull
  sled_at := light.sled.body at pull
  claim over pull in (0deg, 360deg) {
    board_at clear(0.5mm) light.body.body
    board_at clear(0.04mm) light.boot.body
    sled_at clear(0.1mm) light.boot.body
  }
}
