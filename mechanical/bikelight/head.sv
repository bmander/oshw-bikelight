// The light head: the aluminium heat plate the LED's star clamps to, and the printed bezel that
// holds the optic on it.  One head for all three cases.
unit mm
use std
use std.solids (cut, union)
use bikelight.dims (aperture, ear_t, ear_w, head_bore, head_screws, head_x, head_z, holder_h, lip_t,
  m3_clear, m3_head, mcpcb_t, opt_z, oring_bore, plate_h, plate_r, plate_t, plate_w,
  snout_d, snout_l, wire_d, wire_z)
use bikelight.shapes (CylY, Drill, RBoxY)

// 3 mm aluminium, cut flat: its rim and its two faces outside the body and bezel are in the wind.
component HeatPlate() {
  stock := RBoxY(x0: -plate_w / 2, x1: plate_w / 2, y0: -plate_t, y1: 0mm,
    z0: opt_z - plate_h / 2, z1: opt_z + plate_h / 2, r: plate_r)
  body := solid(stock.body)
  wires := Drill(std.front, cu: 0mm, cv: wire_z, d: wire_d)
  wires.body cut body
  repeat s in head_screws {
    hole := Drill(std.front, cu: s.x, cv: s.z, d: m3_clear)
    hole.body cut body
  }
}

// Printed lip down.  The lip presses an O-ring on the optic's rim, which seals the lens and
// holds the optic and the star under it against the plate.
component Bezel() {
  back := -plate_t
  front := back - snout_l
  snout := CylY(x: 0mm, z: opt_z, d: snout_d, y0: front, y1: back)
  body := solid(snout.body)
  sides := [-1, 1]
  repeat s in sides {
    ear := RBoxY(x0: s * head_x - ear_w / 2, x1: s * head_x + ear_w / 2, y0: front, y1: back,
      z0: opt_z - head_z - ear_w / 2, z1: opt_z + head_z + ear_w / 2, r: 4mm)
    ear.body union body
  }
  bore := CylY(x: 0mm, z: opt_z, d: head_bore, y0: back - mcpcb_t - holder_h + 1.2mm, y1: back + 1mm)
  seat := CylY(x: 0mm, z: opt_z, d: oring_bore, y0: front + lip_t, y1: back)
  opening := Drill(std.front, cu: 0mm, cv: opt_z, d: aperture)
  bore.body cut body
  seat.body cut body
  opening.body cut body
  repeat s in head_screws {
    hole := Drill(std.front, cu: s.x, cv: s.z, d: m3_clear)
    sink := CylY(x: s.x, z: s.z, d: m3_head, y0: front - 1mm, y1: back - ear_t)
    hole.body cut body
    sink.body cut body
  }
}
