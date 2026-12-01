// The numbers the case and mount are built from, and what must be true of them whatever the cell.
// A number one part alone reads is in that part.
//
// Frame (all parts of the light share it): x to the rider's left (the USB side), y rearward from
// the front of the printed body, z up from the underside of the sled that carries the board.  The
// beam runs along -y.  KiCad's board X runs along +y, and KiCad's board Y (down) along +x.
unit mm
use std

// -- the v2 board, from hardware/kicad/bikelight/bikelight.kicad_pcb --------------------------
pcb_l := 68mm                   // Edge.Cuts 74..142 in X
pcb_w := 25.5mm                 // Edge.Cuts 93..118.5 in Y
pcb_t := 1.6mm
pcb_hole_y := 3mm               // the four 2 mm holes, in from each end
pcb_hole_x := 9.75mm            // and either side of the board's centreline
sw_y := 29.24mm                 // SW1, from the board's front end
sw_x := -0.53mm                 // and from its centreline
sw_h := 4.3mm                   // PTS645Sx43: the top of the actuator over the board
usb_y := 47.41mm                // J1
usb_face := 12.23mm             // J1's mouth, 0.52 inside the board's edge at 12.75
usb_h := 3.26mm                 // the shell's height, so its axis stands at half of it
jst_x := -0.6mm                 // J2 and J3, under the board
jst_hw := 4mm                   // their half width
jst_h := 6.2mm                  // VERIFY: the taller of PH SM4 and PA PASS side entry, with margin
j3_mouth := 1.19mm              // J3's mouth, inside the board's front end
j2_mouth := 1.71mm              // J2's, inside its rear end
tall_h := 2.6mm                 // everything else on top: D_SMA and the 1210, with margin (L400 is 3)
ind_h := 3mm                    // L400

// -- printing ---------------------------------------------------------------------------------
wall := 2.4mm                   // six 0.4 mm lines
slide := 0.3mm                  // a printed part sliding in another, a side
fit := 0.2mm                    // a printed part located in another, a side

// -- M3 and M5 hardware -----------------------------------------------------------------------
m3_clear := 3.4mm
m3_insert := 4mm                // the hole a brass M3 heat-set insert melts into
m3_insert_l := 5.5mm
m3_head := 6.4mm                // the counterbore for a socket head
m3_nut_af := 5.8mm              // a 5.5 nut, with clearance
m3_nut_t := 2.6mm
m5_clear := 5.2mm
m5_nut_af := 8.3mm
m5_nut_t := 4.2mm
m2_pilot := 1.7mm               // an M2 screw cuts its own thread

// -- the electronics bay, one for all three cases ---------------------------------------------
front_wall := 6.5mm             // an insert deep, and one wall of material behind it
bay_w := 27mm                   // the board and 0.75 a side
sled_t := 2mm
sled_slot := 2.3mm              // the groove it slides in
rib_h := 1.5mm                  // over the sled, holding it down
rib_w := 24.8mm                 // between the ribs
post_h := 6.5mm                 // the board's room for J2 and J3 under it
over_h := 5.8mm                 // and for SW1 and the boot over it
pcb_z := sled_t + post_h        // the board's underside
pcb_top := pcb_z + pcb_t
roof_in := pcb_top + over_h
roof := roof_in + wall
pcb_y := front_wall + 7mm       // the board's front end: 7 for the LED plug and its wires
usb_at := pcb_y + usb_y
button_at := pcb_y + sw_y
wire_rear := 8mm                // behind it: the battery plug and its wires
top_w := bay_w + 2 * wall       // the body's width up here
shoulder_z := 6.5mm             // where the body has come in to it
top_r := 2.5mm
base_r := 4mm

// -- the cells and their contacts -------------------------------------------------------------
cell_fit := 1.2mm               // a cell in its bay, over its diameter
cell_gap := 1mm                 // between two
neck_w := 24mm                  // the widest the bay may open under the sled, and the ledge it
ledge := 2mm                    // stands on where the cells' bay is wider
cell_lead := 0.5mm              // from the tab to the cell: the contact, standing out of its pocket
lead_hw := 1.6mm                // half the slot a contact's lead runs up
contact_rim := 1.5mm            // a boss round its contact
contact := 12mm                 // the plate's pocket, square
contact_t := 0.8mm
tab_t := 3.5mm                  // the sled's front tab, which holds the positive contact
spring := 5mm                   // the negative spring, pressed by the longest cell
boss_min := 1.5mm

// -- the rear: cap, gasket and its three screws -----------------------------------------------
gasket_t := 1mm
cap_t := 4mm
spigot_l := 3mm
spigot_t := 2mm
lobe_w := 8.4mm
lobe_z := roof_in + 3.5mm       // the top screw, over the bay
lobe_top := lobe_z + 4.2mm
lobe_l := 9mm
nook := 7mm                     // the solid either side of the cells, where the other two go
nook_x := 3.7mm                 // in from the body's side
nook_z := 4.4mm                 // up from its floor

// -- the light head, one for all three cases --------------------------------------------------
opt_z := -4.9mm                 // the beam's axis
plate_w := 64mm                 // the aluminium heat plate
plate_h := 60mm
plate_t := 3mm
plate_r := 10mm
head_x := 12mm                  // its four screws, from the beam's axis
head_z := 13.5mm
head_screws := [{x: -head_x, z: opt_z - head_z}, {x: head_x, z: opt_z - head_z},
                {x: -head_x, z: opt_z + head_z}, {x: head_x, z: opt_z + head_z}]
mcpcb_d := 16mm
mcpcb_t := 1.6mm
holder_d := 21.5mm              // Carclo 10425, with the 10195 in it
holder_h := 12.6mm
oring_cs := 1.78mm              // AS568-018: 18.77 x 1.78
oring_od := 22.33mm
oring_gap := 1.4mm              // pressed to this, about a fifth of its section
head_bore := 24.5mm             // the 24..26 DESIGN.md asks
oring_bore := 23mm
aperture := 19mm
snout_d := head_bore + 2 * 2mm
lip_t := 2mm
snout_l := mcpcb_t + holder_h + oring_gap + lip_t
ear_w := 8.4mm                  // a screw's column
ear_t := 3mm                    // under its head
wire_d := 4mm
wire_z := opt_z + 10.1mm        // the LED's wires: beside the MCPCB, and over the sled

// -- the button's boot and the USB opening ----------------------------------------------------
boot_hole := 9mm
boot_stem := 6mm
boot_flange := 16mm
boot_t := 0.8mm
boot_proud := 1.2mm
usb_z := pcb_top + usb_h / 2
usb_w := 13mm                   // a USB-C plug's moulding is 12.35 x 6.5 at most, and has to pass
usb_open_h := 7mm               // through the wall, for J1's mouth is inside the board's edge
usb_r := 2mm

// -- the GoPro interface ----------------------------------------------------------------------
gp_t := 3mm                     // a finger
gp_gap := 3.2mm                 // between two
gp_r := 7.5mm
gp_drop := 10.6mm               // the pivot from what its fingers stand on

// -- the bar clamp ----------------------------------------------------------------------------
bar_wall := 5mm
bar_grip := 1.5mm               // the gap the bolts close
clamp_w := 24mm
clamp_bolt_x := 7mm             // two bolts a side
flange_t := 8mm

// -- heat -------------------------------------------------------------------------------------
led_i := 660mA
led_v := 5.5V
led_heat := 0.65                // what does not leave as light: pessimistic for an XHP50.2

// -- what must be true of them: judged where this file is run (make check) ----------------------
// the board slides in under the boot: nothing but the switch comes near its flange, and
// nothing that passes under its nub is as tall as the switch is
claim over_h - boot_t >= sw_h + 0.3mm
claim sw_h >= usb_h + 0.5mm and sw_h >= ind_h + 0.5mm
// the star, and the wires beside it, inside the bezel's bore
claim (wire_z - opt_z) - wire_d / 2 >= mcpcb_d / 2
claim (wire_z - opt_z) + wire_d / 2 <= head_bore / 2
// the O-ring, inside its seat and pressed by 15 to 30 per cent
claim oring_od <= oring_bore
claim oring_gap <= 0.85 * oring_cs and oring_gap >= 0.7 * oring_cs
// walls round the inserts, and the cap's nooks
claim top_w / 2 - head_x - m3_insert / 2 >= 1.6mm
claim nook_x - m3_insert / 2 >= 1.2mm
claim nook - nook_x - m3_insert / 2 >= 1.2mm
claim front_wall - m3_insert_l >= 0.8mm
