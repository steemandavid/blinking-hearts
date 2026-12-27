// Back cover for the Blinking Heart. Print as is (flat side down), no supports.
// The board drops in from above, parts facing down, and ends up flush with the rim.
include <outline.scad>
fit   = 0.25;   // gap around the board: increase if it does not fit your printer
wall  = 1.4;
base  = 1.4;
room  = 6.4;    // battery holder is 5.75 mm high at most
pcb   = 1.6;
ledge = 1.2;    // support under the board edge
$fn = 48;
module h(d) offset(delta = d) polygon(outline);
// component centre as in KiCad (x right, y down, seen from the back)
module at(x, y) translate([-x, -y]) children();
difference() {
    linear_extrude(base + room + pcb) offset(r = fit + wall) polygon(outline);
    // board
    translate([0, 0, base + room]) linear_extrude(pcb + 1) h(fit);
    // cavity
    translate([0, 0, base]) linear_extrude(room + 1) h(-ledge);
    // battery holder comes close to the edge: remove the ledge there
    translate([0, 0, base]) linear_extrude(room + 1) intersection() {
        h(fit);
        at(0, 3.6) union() { square([34, 6], center = true); square([23.5, 17.5], center = true); square([30, 8.5], center = true); }
    }
    // button: press with a pen or paper clip
    at(0, 15.1) translate([0, 0, -1]) cylinder(d = 3.2, h = base + 2);
    // fingernail notch to lift the board out for a new battery
    translate([20.6, 4, base + room - 1]) cube([5, 9, 6]);
}
