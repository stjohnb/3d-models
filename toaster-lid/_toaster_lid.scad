// =====================================
// Toaster lid
// Drop-on dust cover for the top of a long-slot toaster, split into two
// glued halves that each fit a 256 mm bed.
// =====================================
// Parts:
//   toaster_lid_half_a -> toaster_lid_half_a.stl  (-X half, cable end, carries the joint tongues)
//   toaster_lid_half_b -> toaster_lid_half_b.stl  (+X half, lever end, carries the joint notches)
//   toaster_lid_nameplate -> toaster_lid_nameplate.stl (two lines of raised lettering, glued on across the seam)
//   toaster_lid_whole  -> used by toaster_lid_assembly.scad (viewing aid)
//
// Orientation: Z-up, centred on X/Y, modelled top-face-down: the lid's top
// plate lies on the bed (z = 0) and the skirt rises from it, so both halves
// print as exported without supports. Length runs along X. Both halves are
// modelled in their glued position.

$fn = 64;

include <_toaster_lid_lettering.scad>

// ---- Toaster top plate (mm), from rigid-tape photos, good to about 3 mm ----
plate_l  = 352;  // black top plate length (tape read 348 to 353)
plate_w  = 119;  // black top plate width (tape read 118 to 120)
corner_r = 14;   // lid inner corner radius; below the plate's own, so corners stay loose

// ---- Lid shell ----
clearance  = 2.5;  // gap per side to the plate and the body below it; absorbs 3 mm of error
wall       = 2.6;  // skirt wall thickness
top_t      = 3.0;  // top plate thickness
headroom   = 8;    // allowance over the black plate; the lid rests on the chrome surround (5 mm at most)
skirt_drop = 10;   // skirt reach below the black plate's top surface; side knob is ~50 mm down

// ---- End slots through the skirt (open at the skirt's free edge) ----
lever_slot_w = 44;  // +X end: 35 mm lever knob
tab_slot_w   = 44;  // -X end: 30 mm cable-end tab

// ---- Glue joint at mid-length (slip fit, glue fills the gaps) ----
joint_l     = 25;   // how far each tongue reaches into half B
tongue_w    = 8;    // tongue width, against the skirt's inner face
tongue_rise = 2;    // tongue height above the top plate's inner face
joint_fit   = 0.8;  // gap per face between tongue and notch; locates only, the nameplate carries the load
seam_gap    = 0.8;  // total gap between the two butt faces
bed_limit   = 250;  // usable bed edge

// ---- Nameplate: full-width plate glued on the lid's top, centred over the seam ----
// It is the main structural tie between the halves and covers the seam and both tongues.
// A separate part so the letters print face-up without supports and no glyph is
// cut by the seam. Glyphs are stroke capitals from _toaster_lid_lettering.scad,
// because text() is banned (the browser customizer ships no fonts).
label_1      = "GLUTEN-FREE ONLY.";           // upper, larger line
label_2      = "VIOLATORS WILL BE TOASTED.";  // lower, smaller line
label_1_u    = 2.3;  // mm per glyph-grid unit (cap height is 6 units: 13.8 mm + stroke)
label_1_t    = 2.8;  // line 1 stroke width
label_2_u    = 1.5;  // 9 mm cap height + stroke
label_2_t    = 1.8;  // line 2 stroke width
label_track  = 1.2;  // visible gap between glyphs, in grid units
label_gap    = 10;   // visible gap between the two lines
label_margin = 7;    // minimum lettering margin to the backing's ends
plate_tag_l  = 240;  // nameplate backing length (spans 120 mm each side of the seam)
plate_tag_inset = 2; // backing set in from each long edge of the lid, so by-eye placement never overhangs
plate_tag_t  = 3;    // backing thickness, same as the lid's top
plate_tag_r  = 4;    // backing corner radius
letter_h     = 1.2;  // letter height above the backing
min_feature  = 1.6;  // smallest stroke that prints cleanly (4 x 0.4 mm nozzle)

// ---- Derived ----
inner_l = plate_l + 2 * clearance;
inner_w = plate_w + 2 * clearance;
outer_l = inner_l + 2 * wall;
outer_w = inner_w + 2 * wall;
inner_h = headroom + skirt_drop;
total_h = top_t + inner_h;
slot_w_max = inner_w - 2 * corner_r - 2;
plate_tag_w = outer_w - 2 * plate_tag_inset;  // full lid width less the inset

assert(outer_l / 2 + joint_l <= bed_limit && outer_w <= bed_limit,
       "a lid half does not fit the bed");
assert(lever_slot_w <= slot_w_max && tab_slot_w <= slot_w_max,
       "end slot runs into the corner radius");
assert(plate_tag_l <= bed_limit && plate_tag_w <= bed_limit
       && plate_tag_l < outer_l - 2 * (corner_r + wall),
       "nameplate does not fit the bed or the lid top");
assert(min(label_1_t, label_2_t) >= min_feature,
       "lettering strokes are too thin to print");
assert(6 * label_1_u + label_1_t + label_gap + 6 * label_2_u + label_2_t < plate_tag_w - 2 * label_margin,
       "two lines of lettering do not fit the nameplate width");
assert(tongue_rise < headroom,
       "joint tongue would touch the toaster's top plate");

// Rounded-rectangle vertical prism, centred on X/Y, base at z = 0.
module rrect(l, w, r, h) {
    hull()
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (l / 2 - r), sy * (w / 2 - r), 0])
                cylinder(r = r, h = h);
}

// Slot through the end skirt only; sx = +1 for the +X end.
module end_slot(sx, w) {
    translate([sx * (outer_l / 2 - wall / 2), 0, top_t + (inner_h + 1) / 2])
        cube([wall + 2, w, inner_h + 1], center = true);
}

// The whole lid, top plate on the bed.
module toaster_lid_whole() {
    difference() {
        rrect(outer_l, outer_w, corner_r + wall, total_h);
        translate([0, 0, top_t])
            rrect(inner_l, inner_w, corner_r, inner_h + 1);
        end_slot(1, lever_slot_w);
        end_slot(-1, tab_slot_w);
    }
}

// Both sides of the lid: children are drawn at +Y and mirrored to -Y.
module both_sides() {
    for (m = [0, 1]) mirror([0, m, 0]) children();
}

// -X half (cable end). Its top plate runs on past the seam as two tongues beside the
// skirts; each tongue is thickened upward so it also glues to half B's skirt.
module toaster_lid_half_a() {
    y0 = inner_w / 2 - joint_fit - tongue_w;
    intersection() {
        toaster_lid_whole();
        union() {
            translate([-outer_l, -outer_w, -1])
                cube([outer_l - seam_gap / 2, 2 * outer_w, total_h + 2]);
            both_sides()
                translate([-1, y0, -1]) cube([joint_l + 1, tongue_w, top_t + 1]);
        }
    }
    both_sides() {
        translate([-1, y0, top_t - 0.01])
            cube([joint_l + 1, tongue_w, tongue_rise + 0.01]);
        translate([-joint_l, y0, top_t - 0.01])
            cube([joint_l - seam_gap / 2, tongue_w + joint_fit + 0.01, tongue_rise + 0.01]);
    }
}

// +X half (lever end). Notches through its top plate take half A's tongues.
module toaster_lid_half_b() {
    difference() {
        toaster_lid_whole();
        translate([-outer_l, -outer_w, -1])
            cube([outer_l + seam_gap / 2, 2 * outer_w, total_h + 2]);
        both_sides()
            translate([-1, inner_w / 2 - 2 * joint_fit - tongue_w, -1])
                cube([joint_l + joint_fit + 1, tongue_w + 2 * joint_fit, top_t + 2]);
    }
}

// Nameplate as printed: backing on the bed, letters up, reading along +X, two
// centred lines. The hyphen and full stops are strokes like every glyph, all
// unioned onto the backing, so nothing is a loose island.
module toaster_lid_nameplate() {
    w1 = stroke_line_w(label_1, label_1_u, label_1_t, label_track);
    w2 = stroke_line_w(label_2, label_2_u, label_2_t, label_track);
    assert(max(w1, w2) <= plate_tag_l - 2 * label_margin,
           "lettering runs past the nameplate");
    h1 = 6 * label_1_u + label_1_t;
    h2 = 6 * label_2_u + label_2_t;
    top = (h1 + label_gap + h2) / 2;  // visible block, centred on the backing
    rrect(plate_tag_l, plate_tag_w, plate_tag_r, plate_tag_t);
    translate([0, 0, plate_tag_t - 0.01])
        linear_extrude(height = letter_h + 0.01) {
            translate([0, top - h1 + label_1_t / 2])
                stroke_line_2d(label_1, label_1_u, label_1_t, label_track);
            translate([0, -top + label_2_t / 2])
                stroke_line_2d(label_2, label_2_u, label_2_t, label_track);
        }
}
