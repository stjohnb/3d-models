// Toaster lid - viewing aid: both halves glued, the right way up, with the nameplate
// Render this file to generate toaster_lid_assembly.stl

include <_toaster_lid.scad>

translate([0, 0, total_h])
    rotate([180, 0, 0]) {
        toaster_lid_half_a();
        toaster_lid_half_b();
    }
translate([0, 0, total_h - 0.01])
    toaster_lid_nameplate();
