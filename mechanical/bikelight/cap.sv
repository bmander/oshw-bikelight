// The rear: the cap the cells are changed through, and the gasket under it.
// The cap carries the negative contacts; three M3 screws hold it.
unit mm
use std
use std.solids (cut, union)
use bikelight.dims (cap_t, contact, contact_rim, contact_t, gasket_t, lead_hw, m3_clear, rib_w, roof_in,
  slide, spigot_l, spigot_t)
use bikelight.shapes (Box, Drill)
use bikelight.body (Section, Lobe, Hollow)

// The body's section and its lobe's, between two stations, drilled for the three screws: what the
// cap's plate and the gasket are both cut from.
component Plate(v: group, y0: Length, y1: Length) {
  sec := Section(v)
  plate := solid(std.solids.Prism(sec.loop, from: -y1, to: -y0))
  lobe := Lobe(y0: y0, y1: y1)
  body := solid(plate)
  lobe.body union body
  repeat s in v.screws {
    hole := Drill(std.front, cu: s.x, cv: s.z, d: m3_clear)
    hole.body cut body
  }
}

component Gasket(v: group) {
  stock := Plate(v, y0: v.len, y1: v.len + gasket_t)
  inside := Hollow(v, y0: v.len - 1mm, y1: v.len + gasket_t + 1mm)
  body := solid(stock.body)
  inside.all cut body
}

// A contact plate's square, for the cap's pockets and bosses and the sled's pockets.
component Contact(x: Length, z: Length, y0: Length, y1: Length, rim: Length) {
  hw := contact / 2 + rim
  f := Box(x0: x - hw, x1: x + hw, y0: y0, y1: y1, z0: z - hw, z1: z + hw)
  body := solid(f.body)
}

component Cap(v: group) {
  face_y := v.len + gasket_t
  stock := Plate(v, y0: face_y, y1: face_y + cap_t)
  body := solid(stock.body)

  // the spigot: a frame inside the ribs that aligns the cap and stops the sled, open at its foot
  // for the contacts' wires
  sx := rib_w / 2 - slide
  sy := v.len - spigot_l
  sz0 := slide
  sz1 := roof_in - slide
  rim := Box(x0: -sx, x1: sx, y0: sy, y1: face_y + cap_t, z0: sz0, z1: sz1)
  bore := Box(x0: -sx + spigot_t, x1: sx - spigot_t, y0: sy - 1mm, y1: face_y,
    z0: sz0 + spigot_t, z1: sz1 - spigot_t)
  foot := Box(x0: -8mm, x1: 8mm, y0: sy - 1mm, y1: face_y, z0: sz0 - 1mm, z1: sz0 + 3mm)
  spigot := solid(rim.body)
  bore.body cut spigot
  foot.body cut spigot
  spigot union body

  // a boss for each cell's spring, its pocket taking a contact plate
  repeat v.n as i {
    cx := v.cell_x0 + i * v.pitch
    boss := Contact(x: cx, z: v.cell_z, y0: v.boss_y, y1: face_y + cap_t, rim: contact_rim)
    boss.body union body
    pocket := Contact(x: cx, z: v.cell_z, y0: v.boss_y - 1mm, y1: v.boss_y + contact_t, rim: 0mm)
    pocket.body cut body
    lead := Box(x0: cx - lead_hw, x1: cx + lead_hw, y0: v.boss_y - 1mm, y1: v.boss_y + contact_t,
      z0: v.cell_z, z1: v.cell_z + contact / 2 + 2 * contact_rim)
    lead.body cut body
  }
}
