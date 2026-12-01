// One light, whole, about one cell: the cell's size and count are all that differs between the
// three cases.  Its claims are what the design owes the things it holds.
unit mm
use std
use std.solids
use std.place (seats, below)
use bikelight.dims (boss_min, cell_fit, cell_gap, cell_lead, ear_w, fit, front_wall, gp_drop, gp_r, gp_t,
  head_x, head_z, led_heat, led_i, led_v, ledge, lobe_z, m5_clear, neck_w, nook, nook_x,
  nook_z, opt_z, pcb_l, pcb_y, plate_h, plate_t, plate_w, roof, spring, tab_t, top_w,
  wall, wire_rear)
use bikelight.body (Body)
use bikelight.cap (Cap, Gasket)
use bikelight.sled (Sled)
use bikelight.head (HeatPlate, Bezel)
use bikelight.soft (Boot, UsbPlug)
use bikelight.vendor (Board, Optic, UsbCable, Cell, Handlebar)
use bikelight.mount (Upper, Lower)

// `cell_d` and `cell_l` are the largest the bay takes: a protected cell's, over its wrap.
component Light(cell_d: Length, cell_l: Length, n: Int, bar_d: Length) {
  // what the parts are given: the case, worked out from its cells
  v := {
    n: n,
    cell_d: cell_d,
    pitch: cell_d + cell_gap,
    cell_x0: -(n - 1) / 2 * v.pitch,
    bay_h: cell_d + cell_fit,
    bay: v.bay_h + (n - 1) * v.pitch,
    neck: min(v.bay, neck_w),
    bay_top: if(v.bay > v.neck, -ledge, 0mm),
    bay_bot: v.bay_top - v.bay_h,
    cell_z: v.bay_top - v.bay_h / 2,
    base_z: v.bay_bot - wall,
    w: max(v.bay + 2 * nook, top_w),
    contact_y: front_wall + fit + tab_t,
    cell_y0: v.contact_y + cell_lead,
    cell_y1: v.cell_y0 + cell_l,
    boss_y: v.cell_y1 + spring,
    len: max(pcb_y + pcb_l + wire_rear, v.boss_y + boss_min),
    screws: [{x: 0mm, z: lobe_z}, {x: v.w / 2 - nook_x, z: v.base_z + nook_z},
             {x: nook_x - v.w / 2, z: v.base_z + nook_z}],
    pivot_y: v.len / 2,
    pivot_z: v.base_z - gp_drop,
  }

  body := Body(v)
  cap := Cap(v)
  gasket := Gasket(v)
  sled := Sled(v)
  plate := HeatPlate()
  bezel := Bezel()
  boot := Boot()
  plug := UsbPlug()

  board := Board()
  optic := Optic()
  cable := UsbCable()
  repeat n as i {
    cell := Cell(v, x: v.cell_x0 + i * v.pitch)
    claim cell[i].can.body clear(0.4mm) body.body
    claim cell[i].can.body clear(0.4mm) sled.body
    claim cell[i].can.body clear(0.4mm) cap.body
  }

  // the mount, its pivot in the fingers' holes
  in std.side {
    at_bar := point
    at_bar below(d: upper.pivot_z) body.pivot
  }
  upper := Upper(bar_d: bar_d)
  lower := Lower(bar_d: bar_d)
  upper seats(turn: 0deg, up: std.z, east: std.x) at_bar
  lower seats(turn: 0deg, up: std.z, east: std.x) at_bar
  bar := Handlebar(bar_d: bar_d)
  bar seats(turn: 0deg, up: std.z, east: std.x) at_bar

  // the printed parts among themselves: what slides has room (what mates touches, so has none)
  claim sled.body clear(0.15mm) cap.body
  claim sled.body clear(0.15mm) boot.body
  claim cap.body clear(0.25mm) body.body
  claim boot.stem.body clear(1mm) body.body
  claim upper.body clear(0.05mm) body.body
  claim upper.body clear(0.5mm) lower.body
  claim upper.body clear(5mm) plate.body
  claim bar.body clear(10mm) plate.body

  // and about what is bought
  claim board.body clear(0.5mm) body.body
  claim board.body clear(0.5mm) cap.body
  claim board.j2.body clear(0.2mm) sled.body
  claim board.j3.body clear(0.2mm) sled.body
  claim board.body clear(0.04mm) boot.body
  claim cable.grip.body clear(0.2mm) body.body
  claim cable.shell.body clear(1mm) body.body
  claim optic.holder.body clear(0.5mm) bezel.body
  claim optic.star.body clear(0.5mm) bezel.body

  // heat: what the plate sheds through its rim and the parts of its faces in the air, in kelvin
  // over the air.  45 W/m2K is a 50 mm plate at 5 m/s; 10 is still air and radiation.
  heat := led_i * led_v * led_heat
  pw := plate_w
  ph := plate_h
  ears := (2 * head_x + ear_w) * (2 * head_z + ear_w)
  behind := min(v.w, pw) * (roof - max(v.base_z, opt_z - ph / 2))
  shed := 2 * pw * ph - ears - behind + 2 * (pw + ph) * plate_t
  rise_riding := heat / (45W / 1m^2 * shed)
  rise_still := heat / (10W / 1m^2 * shed)
  claim rise_riding <= 15
  claim rise_still <= 50

  // the fingers at the pivot: 300 g shaken at 10 g, the beam's axis its lever, across the layers
  shake := 300g * 98.1m / 1s^2
  lever := opt_z - v.pivot_z
  finger_w := 2 * gp_r
  holed := 1 - (m5_clear / finger_w)^3
  modulus := 2 * gp_t * finger_w^2 / 6 * holed
  stress := shake * lever / modulus
  claim stress <= 8MPa
}
