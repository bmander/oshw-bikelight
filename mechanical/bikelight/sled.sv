// The sled: the board screws to its top, the positive contacts stand in the tab at its front, and
// it slides into the body's groove from the rear.  Printed standing on that tab; the board's four
// posts lean out at 45 degrees, so it wants no supports.
unit mm
use std
use std.solids (cut, union)
use bikelight.dims (bay_w, contact_t, fit, front_wall, lead_hw, m2_pilot, pcb_hole_x, pcb_hole_y, pcb_l,
  pcb_y, pcb_z, post_h, sled_t, slide, spigot_l)
use bikelight.shapes (Box, CylZ, Poly)
use bikelight.cap (Contact)

// A post for one of the board's holes: a leaning block, its M2 pilot down it.
component Post(x: Length, y: Length) {
  foot := sled_t - 0.5mm
  side := Poly(std.side, at: [(y - 2.5mm - post_h, foot), (y + 2.5mm, foot),
    (y + 2.5mm, pcb_z), (y - 2.5mm, pcb_z)])
  block := solid(std.solids.Prism(side.sec, from: x - 2.3mm, to: x + 2.3mm))
  pilot := CylZ(x: x, y: y, d: m2_pilot, z0: pcb_z - 6mm, z1: pcb_z + 1mm)
  body := solid(block)
  pilot.body cut body
}

component Sled(v: group) {
  y0 := front_wall + fit
  y1 := v.len - spigot_l - fit
  sx := bay_w / 2 - fit
  plate := Box(x0: -sx, x1: sx, y0: y0, y1: y1, z0: 0mm, z1: sled_t)
  body := solid(plate.body)

  // the tab, through the neck and across the cells' bay
  tab_n := Box(x0: -v.neck / 2 + slide, x1: v.neck / 2 - slide, y0: y0, y1: v.contact_y,
    z0: v.cell_z, z1: sled_t)
  tab := Box(x0: -v.bay / 2 + slide, x1: v.bay / 2 - slide, y0: y0, y1: v.contact_y,
    z0: v.bay_bot + slide, z1: v.bay_top - slide)
  tab_n.body union body
  tab.body union body

  ends := [pcb_hole_y, pcb_l - pcb_hole_y]
  repeat e in ends {
    l := Post(x: pcb_hole_x, y: pcb_y + e)
    r := Post(x: -pcb_hole_x, y: pcb_y + e)
    l.body union body
    r.body union body
  }

  // each cell's contact, its pocket in the tab's rear face, and its lead up through the plate
  repeat v.n as i {
    pocket := Contact(x: v.cell_x0 + i * v.pitch, z: v.cell_z,
      y0: v.contact_y - contact_t, y1: v.contact_y + 1mm, rim: 0mm)
    pocket.body cut body
    wx := (i - (v.n - 1) / 2) * 10mm
    lead := Box(x0: wx - lead_hw, x1: wx + lead_hw, y0: v.contact_y - 1.6mm, y1: v.contact_y + 3mm,
      z0: v.cell_z, z1: sled_t + 1mm)
    lead.body cut body
  }
}
