// The printed body: printed standing on its front face it is one section carried up, and what
// stands off it (the fingers, the rear lobe) leans out at 45 degrees, so it wants no supports.
unit mm
use std
use std.solids (cut, union, common)
use bikelight.dims (base_r, bay_w, boot_hole, button_at, front_wall, gp_gap, gp_r, gp_t, head_screws,
  lobe_l, lobe_top, lobe_w, m3_insert, m3_insert_l, m5_clear, rib_h, rib_w, roof,
  roof_in, shoulder_z, sled_slot, sw_x, top_r, top_w, usb_at, usb_open_h, usb_r, usb_w,
  usb_z, wire_d, wire_z)
use bikelight.shapes (Box, CylY, CylZ, Drill, Poly, RBoxX, RBoxY)

// The body's section, seen from the front; the cap and the gasket are cut to it too.
component Section(v: group) {
  in std.front {
    a := point
    b := point
    c := point
    d := point
    e := point
    f := point
    g := point
    h := point
    fix((-v.w / 2, v.base_z)) a
    fix((v.w / 2, v.base_z)) b
    fix((v.w / 2, 0mm)) c
    fix((top_w / 2, shoulder_z)) d
    fix((top_w / 2, roof)) e
    fix((-top_w / 2, roof)) f
    fix((-top_w / 2, shoulder_z)) g
    fix((-v.w / 2, 0mm)) h
    loop := (base := line(a, b)) -> round(r: base_r) (left := line(b, c)) ->
            (l_slope := line(c, d)) -> (l_top := line(d, e)) -> round(r: top_r)
            (top := line(e, f)) -> round(r: top_r) (r_top := line(f, g)) ->
            (r_slope := line(g, h)) -> (right := line(h, a)) -> round(r: base_r) close
  }
}

// The lobe over the roof that the cap's top screw goes in: the body's, the cap's and the gasket's.
component Lobe(y0: Length, y1: Length) {
  stock := RBoxY(x0: -lobe_w / 2, x1: lobe_w / 2, y0: y0, y1: y1,
    z0: roof_in + 0.5mm, z1: lobe_top, r: 1.2mm)
  body := solid(stock.body)
}

// The USB plug's opening through the rider's left, grown by `g` a side: the bung's is shrunk.
component UsbOpening(x0: Length, x1: Length, g: Length) {
  f := RBoxX(x0: x0, x1: x1, y0: usb_at - usb_w / 2 - g, y1: usb_at + usb_w / 2 + g,
    z0: usb_z - usb_open_h / 2 - g, z1: usb_z + usb_open_h / 2 + g, r: usb_r + g)
  body := solid(f.body)
}

// What is hollow in the section, between two stations: the sled's groove, the bay over its ribs,
// and the cells' bay under it through the neck.  They run into one another, so none only touches.
component Hollow(v: group, y0: Length, y1: Length) {
  slot := Box(x0: -bay_w / 2, x1: bay_w / 2, y0: y0, y1: y1, z0: 0mm, z1: sled_slot)
  ribs := Box(x0: -rib_w / 2, x1: rib_w / 2, y0: y0, y1: y1, z0: 0mm, z1: roof_in)
  over := Box(x0: -bay_w / 2, x1: bay_w / 2, y0: y0, y1: y1, z0: sled_slot + rib_h, z1: roof_in)
  neck := Box(x0: -v.neck / 2, x1: v.neck / 2, y0: y0, y1: y1, z0: v.cell_z, z1: sled_slot)
  cells := Box(x0: -v.bay / 2, x1: v.bay / 2, y0: y0, y1: y1, z0: v.bay_bot, z1: v.bay_top)
  all := solid(slot.body)
  ribs.body union all
  over.body union all
  neck.body union all
  cells.body union all
}

component Body(v: group) {
  sec := Section(v)
  outer := solid(std.solids.Prism(sec.loop, from: -v.len, to: 0mm))

  // the rear lobe, leaning out of the roof
  lobe_y := v.len - lobe_l
  lobe_foot := lobe_y - (lobe_top - roof)
  lobe := Lobe(y0: lobe_foot, y1: v.len)
  lean_f := Poly(std.side, at: [(lobe_foot, roof_in), (v.len + 1mm, roof_in),
    (v.len + 1mm, lobe_top + 1mm), (lobe_y + 1mm, lobe_top + 1mm), (lobe_foot, roof)])
  lean := solid(std.solids.Prism(lean_f.sec, from: -lobe_w, to: lobe_w))
  lean common lobe.body

  // the two GoPro fingers, under the middle: each a disc with its sides leaning out to the floor
  in std.side {
    pivot := point
    fix((v.pivot_y, v.pivot_z)) pivot
    fa := point hint((v.pivot_y - 20mm, v.base_z + 1mm))
    fb := point hint((v.pivot_y + 20mm, v.base_z + 1mm))
    fix(y == v.base_z + 1mm) fa
    fix(y == v.base_z + 1mm) fb
    t1 := point hint((v.pivot_y - 5.3mm, v.pivot_z - 5.3mm))
    t2 := point hint((v.pivot_y + 5.3mm, v.pivot_z - 5.3mm))
    finger := (fl := line(fa, t1)) -> tangent (tip := arc(center: pivot)) -> tangent
              (fr := line(t2, fb)) -> (root := line(fb, fa)) -> close
    radius(gp_r) tip
    std.side.u angle(-45deg) fl
    std.side.u angle(45deg) fr
  }
  f_in := gp_gap / 2
  f_out := f_in + gp_t
  finger_l := solid(std.solids.Prism(finger, from: f_in, to: f_out))
  finger_r := solid(std.solids.Prism(finger, from: -f_out, to: -f_in))
  pin := Drill(std.side, cu: v.pivot_y, cv: v.pivot_z, d: m5_clear)

  inside := Hollow(v, y0: front_wall, y1: v.len + 1mm)

  // the LED's wires through the front wall, the button through the roof, the USB plug through the left
  wires := CylY(x: 0mm, z: wire_z, d: wire_d, y0: -1mm, y1: front_wall + 1mm)
  button := CylZ(x: sw_x, y: button_at, d: boot_hole, z0: roof_in - 1mm, z1: roof + 1mm)
  usb := UsbOpening(x0: bay_w / 2 - 1mm, x1: top_w / 2 + 1mm, g: 0mm)

  body := solid(outer)
  lobe.body union body
  finger_l union body
  finger_r union body
  inside.all cut body
  pin.body cut body
  wires.body cut body
  button.body cut body
  usb.body cut body

  // an insert at each of the head's screws, and of the cap's
  repeat s in head_screws {
    front := CylY(x: s.x, z: s.z, d: m3_insert, y0: -1mm, y1: m3_insert_l)
    front.body cut body
  }
  repeat s in v.screws {
    rear := CylY(x: s.x, z: s.z, d: m3_insert, y0: v.len - m3_insert_l, y1: v.len + 1mm)
    rear.body cut body
  }
}
