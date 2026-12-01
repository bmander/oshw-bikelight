// What is bought, as the room it takes: the case is claimed clear of these, never drawn from them.
unit mm
use std
use std.solids (union)
use bikelight.dims (button_at, holder_d, holder_h, ind_h, j2_mouth, j3_mouth, jst_h, jst_hw, jst_x, mcpcb_d,
  mcpcb_t, opt_z, pcb_l, pcb_top, pcb_w, pcb_y, pcb_z, plate_t, sw_h, sw_x, tall_h,
  usb_at, usb_face, usb_h, usb_z)
use bikelight.shapes (Box, CylX, CylY, CylZ, RBoxX)

// The v2 board, populated, with its two plugs in.
component Board() {
  y := pcb_y
  z := pcb_top
  pcb := Box(x0: -pcb_w / 2, x1: pcb_w / 2,
    y0: y, y1: y + pcb_l, z0: pcb_z, z1: z)
  low := Box(x0: -11.8mm, x1: 11.8mm, y0: y + 10mm, y1: y + pcb_l - 10mm,
    z0: z - 0.5mm, z1: z + tall_h)
  ind := Box(x0: 0mm, x1: 4.1mm, y0: y + 19.2mm, y1: y + 23.4mm,
    z0: z - 0.5mm, z1: z + ind_h)
  sw := Box(x0: sw_x - 3.1mm, x1: sw_x + 3.1mm,
    y0: button_at - 3.1mm, y1: button_at + 3.1mm, z0: z - 0.5mm, z1: z + 3.6mm)
  act := CylZ(x: sw_x, y: button_at, d: 3.5mm,
    z0: z, z1: z + sw_h)
  usb := Box(x0: usb_face - 7.3mm, x1: usb_face,
    y0: usb_at - 4.47mm, y1: usb_at + 4.47mm,
    z0: z - 0.5mm, z1: z + usb_h)
  j3 := Box(x0: jst_x - jst_hw,
    x1: jst_x + jst_hw, y0: y + j3_mouth - 3mm, y1: y + 9mm,
    z0: pcb_z - jst_h, z1: pcb_z + 0.5mm)
  j2 := Box(x0: jst_x - jst_hw,
    x1: jst_x + jst_hw, y0: y + pcb_l - 9mm,
    y1: y + pcb_l - j2_mouth + 4mm,
    z0: pcb_z - jst_h, z1: pcb_z + 0.5mm)
  body := solid(pcb.body)
  low.body union body
  ind.body union body
  sw.body union body
  act.body union body
  usb.body union body
  j3.body union body
  j2.body union body
}

// A USB-C plug in J1: its shell, and its moulding up against the board's edge.
component UsbCable() {
  shell := Box(x0: usb_face - 5.5mm, x1: pcb_w / 2 + 1mm,
    y0: usb_at - 4.2mm, y1: usb_at + 4.2mm, z0: usb_z - 1.25mm, z1: usb_z + 1.25mm)
  grip := RBoxX(x0: pcb_w / 2 + 0.1mm, x1: pcb_w / 2 + 20mm,
    y0: usb_at - 12.35mm / 2, y1: usb_at + 12.35mm / 2,
    z0: usb_z - 3.25mm, z1: usb_z + 3.25mm, r: 2mm)
}

// One cell, the longest that fits.
component Cell(v: group, x: Length) {
  can := CylY(x: x, z: v.cell_z, d: v.cell_d,
    y0: v.cell_y0, y1: v.cell_y1)
}

// The star, the optic in its holder, and the O-ring as it is pressed.
component Optic() {
  y := -plate_t
  star := CylY(x: 0mm, z: opt_z, d: mcpcb_d,
    y0: y - mcpcb_t, y1: y)
  holder := CylY(x: 0mm, z: opt_z, d: holder_d,
    y0: y - mcpcb_t - holder_h, y1: y - mcpcb_t)
}

// The handlebar, in the mount's frame.
component Handlebar(bar_d: Length) {
  tube := CylX(y: 0mm, z: 0mm, d: bar_d, x0: -60mm, x1: 60mm)
  body := solid(tube.body)
}
