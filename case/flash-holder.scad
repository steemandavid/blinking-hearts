// Flashing holder for the Blinking Heart: the pin lies in it face down, on four pogo pins.
// Two parts, both printed as exported, no supports, one colour. Seen from above = back of the pin.
include <outline.scad>
part = "both";      // "plate", "base" or "both" (preview)
// pogo pin PG1000-01-010P, LCSC C49451494
barrel_hole = 1.7;  // barrel is 1.5: make smaller/larger if the pins are loose/do not fit
flange_hole = 2.6;  // flange is 2.0
free_len = 7.2;     // flange underside to tip, uncompressed
press    = 1.0;     // how far the board pushes the tips in (2.2 available)
seat     = 0.7;     // counterbore; the flange (0.5) rests against its top
fit = 0.25;         // gap around the board
pcb = 1.6;
floor_z = seat - 0.5 + free_len - press;    // board rests here: 6.4
top_z   = floor_z + pcb + 0.4;
px = 28; py1 = 25; py2 = 27;                // plate: half width, top, bottom
arm_in = 22.35; arm_t = 1.6; hook = 0.8;
$fn = 64;
// name, x, y (from above), as on the board
pins = [["G", 6.2, 4.2], ["D-", -6.2, 4.2], ["D+", 4.2, -7.4], ["3V", -4.2, -7.4]];
module plate2d(d = 0) offset(delta = d) translate([-px, -py2]) square([2 * px, py1 + py2]);
module side() for (s = [-1, 1]) scale([s, 1, 1]) children();
module plate() {
    difference() {
        linear_extrude(top_z) plate2d();
        translate([0, 0, floor_z]) linear_extrude(5) offset(delta = fit) polygon(outline);
        for (p = pins) translate([p[1], p[2], -1]) {
            cylinder(d = barrel_hole, h = 20);
            cylinder(d = flange_hole, h = seat + 1);
            // pin name, readable from below
            translate([p[1] > 0 ? 7 : -7, 0, 0]) linear_extrude(1.5) mirror([1, 0]) text(p[0], size = 4, halign = "center", valign = "center", font = "DejaVu Sans:style=Bold");
        }
        // room for the LED and its solder joints
        translate([-4.2, -3.8, floor_z - 2.2]) cube([8.4, 5.6, 5]);
        // spring arms: slots on both sides and around the free end
        side() {
            translate([arm_in - 1, -9, -1]) cube([1, 23, 20]);
            translate([arm_in + arm_t, -9, -1]) cube([1.5, 23, 20]);
            translate([arm_in - 1, 12.5, -1]) cube([arm_t + 2.5, 1.5, 20]);
        }
        // finger notch to lift the pin out
        translate([0, -py2, floor_z + 6]) rotate([90, 0, 0]) cylinder(d = 14, h = 14, center = true);
    }
    // hooks over the board edge, with finger tabs
    side() translate([0, 12.5, 0]) rotate([90, 0, 0]) linear_extrude(7)
        polygon([[arm_in, top_z - 1], [arm_in, floor_z + pcb + 0.15], [arm_in - hook, floor_z + pcb + 0.15], [arm_in - hook, floor_z + pcb + 0.6],
                 [arm_in + 0.6, floor_z + pcb + 2.6], [arm_in + 0.6, floor_z + pcb + 6], [arm_in + arm_t, floor_z + pcb + 6], [arm_in + arm_t, top_z - 1]]);
}
deep = 9; bot = 1.6; gap = 0.2;
module base() difference() {
    linear_extrude(bot + deep + 5) offset(r = 2 + gap) plate2d();
    translate([0, 0, bot + deep]) linear_extrude(20) plate2d(gap);          // plate drops in here
    translate([0, 0, bot]) linear_extrude(20) plate2d(-2);                  // room for the wires, leaves a ledge
    translate([0, 0, -1]) cylinder(d = 18, h = 10);                         // push the plate out from below
    translate([0, py1 - 5, bot + 3.5]) rotate([-90, 0, 0]) hull() { cylinder(d = 5, h = 20); translate([0, -20, 0]) cylinder(d = 5, h = 20); }   // USB cable
    for (x = [-5, 3]) translate([x, py1 - 8, -1]) cube([2, 4, 10]);         // cable tie: strain relief
}
if (part != "base") translate([0, 0, part == "both" ? bot + deep : 0]) plate();
if (part != "plate") base();
