// The TPU parts that are not flat: the button's boot and the USB plug.
unit mm
use std
use std.solids (union)
use bikelight.dims (bay_w, boot_flange, boot_proud, boot_stem, boot_t, button_at, pcb_top, roof, roof_in,
  sw_h, sw_x, top_w, usb_at, usb_open_h, usb_w, usb_z)
use bikelight.shapes (CylZ, RBoxX)
use bikelight.body (UsbOpening)

// Stuck up under the roof by its flange, which is the diaphragm: the stem through the roof is
// pressed, and its nub stands on SW1.
component Boot() {
  flange := CylZ(x: sw_x, y: button_at, d: boot_flange, z0: roof_in - boot_t, z1: roof_in)
  stem := CylZ(x: sw_x, y: button_at, d: boot_stem, z0: pcb_top + sw_h + 0.05mm, z1: roof + boot_proud)
  body := solid(flange.body)
  stem.body union body
}

// A bung with a flange to pull it by.
component UsbPlug() {
  bung := UsbOpening(x0: bay_w / 2 + 0.2mm, x1: top_w / 2 + 0.5mm, g: -0.1mm)
  flange := RBoxX(x0: top_w / 2, x1: top_w / 2 + 1.2mm,
    y0: usb_at - usb_w / 2 - 1.5mm, y1: usb_at + usb_w / 2 + 4mm,
    z0: usb_z - usb_open_h / 2 - 1.2mm, z1: usb_z + usb_open_h / 2 + 1.2mm, r: 2.5mm)
  body := solid(bung.body)
  flange.body union body
}
