// The handlebar mount: two printed halves about the bar, the upper carrying the three GoPro
// fingers.  Drawn in its own frame: x along the bar, z up, the origin at the bar's centre.
// Print each half on its split face.  Four M3 x 16 and nuts close it, one M5 x 20 and nut is the pivot.
unit mm
use std
use std.solids (cut, union, common)
use bikelight.dims (bar_grip, bar_wall, clamp_bolt_x, clamp_w, flange_t, gp_drop, gp_gap, gp_r, gp_t,
  m3_clear, m3_head, m3_nut_af, m3_nut_t, m5_clear, m5_nut_af, m5_nut_t)
use bikelight.shapes (Box, CylX, CylZ, Drill, Hex)

corners := [(-1, -1), (1, -1), (-1, 1), (1, 1)]

// A half of the clamp, the one above: the ring and its flanges, bored and drilled.
component Half(bar_d: Length) {
  r_out := bar_d / 2 + bar_wall
  bolt_y := r_out + 2.2mm
  flange_y := bolt_y + 4.5mm
  flange_z := bar_grip / 2 + flange_t
  hw := clamp_w / 2
  ring := CylX(y: 0mm, z: 0mm, d: 2 * r_out, x0: -hw, x1: hw)
  flange := Box(x0: -hw, x1: hw, y0: -flange_y, y1: flange_y, z0: bar_grip / 2, z1: flange_z)
  above := Box(x0: -hw - 1mm, x1: hw + 1mm, y0: -flange_y - 1mm, y1: flange_y + 1mm,
    z0: bar_grip / 2, z1: r_out + 1mm)
  bar := Drill(std.side, cu: 0mm, cv: 0mm, d: bar_d)
  body := solid(ring.body)
  flange.body union body
  above.body common body
  bar.body cut body
  repeat c in corners {
    bolt := Drill(std.top, cu: c.x * clamp_bolt_x, cv: c.y * bolt_y, d: m3_clear)
    bolt.body cut body
  }
}

component Upper(bar_d: Length) {
  half := Half(bar_d: bar_d)
  pivot_z := half.r_out + gp_drop
  body := solid(half.body)

  // three fingers on the pivot, the rider's left one thick enough to trap the M5 nut
  in std.side {
    pivot := point
    fix((0mm, pivot_z)) pivot
    a := point hint((-7.5mm, 0mm))
    b := point hint((7.5mm, 0mm))
    s := point hint((7.5mm, pivot_z))
    e := point hint((-7.5mm, pivot_z))
    fix(y == half.r_out - 5mm) a
    fix(y == half.r_out - 5mm) b
    finger := (foot := line(a, b)) -> vertical (fr := line(b, s)) -> tangent (tip := arc(center: pivot)) ->
              tangent vertical (fl := line(e, a)) -> close
    radius(gp_r) tip
  }
  in0 := gp_t / 2
  in1 := in0 + gp_gap
  in2 := in1 + gp_t
  in3 := in2 + m5_nut_t
  mid := solid(std.solids.Prism(finger, from: -in0, to: in0))
  right := solid(std.solids.Prism(finger, from: -in2, to: -in1))
  left := solid(std.solids.Prism(finger, from: in1, to: in3))
  pin := Drill(std.side, cu: 0mm, cv: pivot_z, d: m5_clear)
  nut := Hex(std.side, cu: 0mm, cv: pivot_z, af: m5_nut_af, from: in2, to: in3 + 1mm)
  mid union body
  right union body
  left union body
  pin.body cut body
  nut.body cut body

  repeat c in corners {
    sink := CylZ(x: c.x * clamp_bolt_x, y: c.y * half.bolt_y, d: m3_head,
      z0: half.flange_z - 1.5mm, z1: half.r_out)
    sink.body cut body
  }
}

component Lower(bar_d: Length) {
  half := Half(bar_d: bar_d) mirrored(top)
  body := solid(half.body)
  repeat c in corners {
    nut := Hex(std.top, cu: c.x * clamp_bolt_x, cv: c.y * half.bolt_y, af: m3_nut_af,
      from: -half.r_out - 1mm, to: -half.flange_z + m3_nut_t)
    nut.body cut body
  }
}

preview {
  u := Upper(bar_d: 31.8mm)
  l := Lower(bar_d: 31.8mm)
}
