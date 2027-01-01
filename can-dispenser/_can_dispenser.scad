// =====================================
// Can dispenser
// Gravity-feed rack for tinned food: one column of four sloping levels, six
// tins deep, loaded and emptied from the front (last in, first out). Tins lie
// on their sides and roll on thin ledges that carry their end rims. The concept
// follows the MakerWorld "Canned Food Dispenser" by Ralph & Panda; the geometry
// here is original.
// =====================================
// Parts (one column):
//   can_dispenser_wall_<left|right>_<front|back>_<lower|upper> -> 8 wall panels, printed flat
//   can_dispenser_key        -> bow-tie key across the wall's horizontal seam (8 per column)
//   can_dispenser_strap      -> U strap tying the walls: 2 under, 2 over (4 per column)
//   can_dispenser_back_tie   -> cross bar between the walls: 4 behind the tins, 1 under them (5 per column)
//   can_dispenser_assembly   -> preview with tins in place, not for printing
//
// Walls are open frames of full-thickness members, all flush on the inside face.
// A guide strip runs along each level at tin-axle height, where a skewed tin's
// rim touches, so rims never cross a window edge. Every joint and fixing stays
// within the wall thickness.
//
// Coordinates as installed: Z-up, shelf surface z = 0, X across the column
// (centred), Y from the front (the front tin's nose is y = 0) to the back.

$fn = 64;

// ---- Shelf opening (mm) ----
shelf_h = 337;
shelf_d = 490;

// ---- Tin (mm) ----
tin_d      = 75;   // over the rims: every height and depth is sized on this
tin_body_d = 73;   // between the rims, only drawn in the assembly
tin_rim_w  = 3;    // only drawn in the assembly
tin_l      = 110;

// ---- Layout ----
levels     = 4;
tins_deep  = 6;
ramp_deg   = 2;    // slope of every level, down towards the front
top_margin = 2;    // highest tin to the shelf above
base_h     = 3.5;  // shelf to the bottom ledge under the front tin
run_spare  = 6;    // slack behind a full row
seam_drop  = 0.4;  // back panels' ledges sit this much higher, so the seam is a step down
side_clear = 2;    // tin end to wall, each side

// ---- Walls and ledges (mm) ----
wall_t       = 7;
frame_w      = 5;    // perimeter member of each panel
rail_h       = 5;    // in-wall rail behind each ledge
guide_w      = 4;    // strip at tin-axle height, where a skewed rim touches
brace_w      = 4;
ledge_w      = 10;
ledge_t      = 2.4;
ledge_lead   = 3;    // ledge runs this far in front of the front tin's contact
stop_h       = 3;    // detent bump above the ledge line: a tin is rolled over it
stop_len     = 8;
back_stop_h  = 20;
back_stop_t  = 3;
back_bay     = 9;    // wall behind the back stops, for the back ties
seam_gap     = 0.1;  // each panel edge is held back this far from a seam
bed_limit    = 250;

// ---- Seams (mm) ----
key_half    = 6;    // bow-tie key reach into each panel
key_neck    = 5;
key_end     = 8;
key_depth   = 5;    // pocket depth from the outer face, leaving a skin on the inside
key_fit     = 0.1;  // per side
key_pad     = 3;    // frame left around a key pocket
ridge_h     = 2;    // V ridge on the lower panels, keeps the horizontal seam flush
ridge_fit   = 0.2;
edge_break  = 0.6;  // chamfer on the inside edges of the vertical seam

// ---- Ties and fasteners (mm) ----
fit         = 0.2;
strap_t     = 2;
strap_w     = 13;
tab_t       = 3.8;
tab_h       = 18;
tab_pocket  = 4.2;  // depth of the tab's pocket in the wall's outer face
tab_nut_t   = 2.6;
tab_screw_z = 11.5;
tie_d       = 8;
tie_h       = 40;
tie_screw   = 24;   // spacing of a tie's two screws per end
tie_rail    = 8;    // tie rails beside its middle window
nut_inset   = 4;
screw_d     = 3.4;  // M3 clearance
csk_d       = 6.4;  // M3 countersunk head
nut_af      = 5.7;  // M3 nut across flats, with clearance
nut_t       = 2.6;
eps         = 0.01;

// ---- Derived ----
tin_r       = tin_d / 2;
lane_w      = tin_l + 2 * side_clear;
fall        = (tins_deep - 1) * tin_d * sin(ramp_deg);
level_pitch = (shelf_h - top_margin - seam_drop - base_h - tin_d - fall) / (levels - 1);
tin_gap     = level_pitch * cos(ramp_deg) - tin_d;   // between stacked tins
ledge_gap   = tin_gap - ledge_t;                     // tin to the ledge above
stop_a      = sqrt(tin_r * tin_r - (tin_r - stop_h) * (tin_r - stop_h));
y_c0        = tin_r;                                 // front tin centre
run_back    = (tins_deep - 0.5) * tin_d + run_spare; // front contact to back stop, along the ramp
wall_front  = y_c0 - stop_a - stop_len;
wall_back   = y_c0 + run_back + back_stop_t + back_bay;
wall_top    = shelf_h - 5;
split_y     = y_c0 + 2.7 * tin_d;
guide1_top  = base_h + level_pitch + (wall_back - y_c0) * tan(ramp_deg) + seam_drop + tin_r / cos(ramp_deg) + guide_w / 2;
rail2_under = base_h + 2 * level_pitch - (y_c0 - wall_front) * tan(ramp_deg) - rail_h;
split_z     = (guide1_top + rail2_under) / 2;        // clear of every rail and guide strip
top_tin_z   = base_h + (levels - 1) * level_pitch + fall + seam_drop + tin_d;
under_ys    = [wall_front + frame_w + fit, split_y - 130];
over_ys     = [wall_front + frame_w + fit, split_y - frame_w - fit - strap_w];
key_ys      = [split_y - 170, split_y - 50, split_y + 50, split_y + 170];
tie_zs      = [split_z * 0.3, split_z - 30, split_z + 30, wall_top - 30];
under_tie_y = split_y + 120;
tin_top_over = base_h + (levels - 1) * level_pitch + (over_ys[1] + strap_w - y_c0) * tan(ramp_deg) + tin_d / cos(ramp_deg);

assert(wall_back <= shelf_d - 5, "the rack is too deep for the shelf");
assert(top_tin_z <= shelf_h - top_margin + eps, "the top tins do not fit under the shelf above");
assert(wall_top + strap_t <= shelf_h - 3, "the top strap does not fit under the shelf above");
assert(ledge_gap >= 3, "too little room between a tin and the ledge above: tin too big for this many levels");
assert(stop_h <= tin_gap - 1.5, "the detent bump is too high to roll a tin over under the level above");
assert(ledge_w - 2 * side_clear >= 5, "a tin pushed to one side would leave its ledge");
assert(split_y - wall_front <= bed_limit && wall_back - split_y <= bed_limit, "a wall panel is too long for the bed");
assert(split_z <= bed_limit && wall_top - split_z <= bed_limit, "a wall panel is too tall for the bed");
assert((rail2_under - guide1_top) / 2 >= frame_w + 3, "the horizontal seam does not fit between a guide strip and the rail above");
assert(base_h + (under_tie_y - y_c0) * tan(ramp_deg) + seam_drop - ledge_t >= tie_d + 0.5, "the under tie does not fit below the bottom ledge");
assert(tin_top_over + 0.5 <= wall_top, "a tin touches the strap over the walls");
assert(wall_t - tab_pocket >= 2.5 && wall_t - key_depth >= 1.5, "the wall is too thin for its pockets");

// Ledge line of level k (0 = bottom) at depth y, on the front panels.
function line_z(k, y) = base_h + k * level_pitch + (y - y_c0) * tan(ramp_deg);
// Seam bolts sit in the open windows, where an M3 x 16 can slide in beside the seam:
// the lowest above level 0's guide strip, the others between a rail and its strip.
bolt_zs = [for (k = [0 : levels - 1]) line_z(k, split_y) + (k == 0 ? tin_r + 14 : tin_r / 2)];

// 2D drawn as [y, z], extruded along X from x0 to x1.
module yz(x0, x1) {
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();
}

// Ledge, detent bump and back stop of level k, in the Y-Z plane.
module level_ribs_2d(k, dz = 0) {
    translate([y_c0, line_z(k, y_c0) + dz]) rotate(ramp_deg) {
        translate([-ledge_lead, -ledge_t]) square([ledge_lead + run_back + back_stop_t, ledge_t]);
        translate([-stop_a - stop_len, stop_h - ledge_t]) square([stop_len, ledge_t]);
        translate([run_back, 0]) square([back_stop_t, back_stop_h]);
    }
}

// In-wall rail and guide strip of level k, running from the front post to the back post.
module level_frame_2d(k, dz = 0) {
    translate([y_c0, line_z(k, y_c0) + dz]) rotate(ramp_deg) {
        translate([-tin_d, -rail_h]) square([run_back + 2 * tin_d, rail_h]);
        translate([-tin_d, tin_r - guide_w / 2]) square([run_back + 2 * tin_d, guide_w]);
    }
}

module brace_2d(a, b) {
    hull() for (p = [a, b]) translate(p) circle(d = brace_w);
}

// Perimeter and crossed braces of one panel between [y0, z0] and [y1, z1].
module panel_frame_2d(y0, z0, y1, z1) {
    m = frame_w / 2;
    difference() {
        translate([y0, z0]) square([y1 - y0, z1 - z0]);
        translate([y0 + frame_w, z0 + frame_w]) square([y1 - y0 - 2 * frame_w, z1 - z0 - 2 * frame_w]);
    }
    brace_2d([y0 + m, z0 + m], [y1 - m, z1 - m]);
    brace_2d([y0 + m, z1 - m], [y1 - m, z0 + m]);
}

module wall_frame_2d() {
    intersection() {
        translate([wall_front, 0]) square([wall_back - wall_front, wall_top]);
        union() {
            for (y = [[wall_front, split_y], [split_y, wall_back]], z = [[0, split_z], [split_z, wall_top]])
                panel_frame_2d(y[0], z[0], y[1], z[1]);
            // back post, wide enough for the tie screws
            translate([wall_back - back_bay, 0]) square([back_bay, wall_top]);
            // pads round the key pockets, the strap tabs and the under tie's screws
            for (y = key_ys)
                translate([y - key_end / 2 - key_pad, split_z - key_half - key_pad])
                    square([key_end + 2 * key_pad, 2 * (key_half + key_pad)]);
            for (y = under_ys) translate([y - 4, 0]) square([strap_w + 8, tab_h + 4]);
            for (y = over_ys) translate([y - 4, wall_top - tab_h - 2]) square([strap_w + 8, tab_h + 2]);
            translate([under_tie_y, 0]) square([tie_h, tie_d + 1]);
            intersection() {
                for (k = [0 : levels - 1]) level_frame_2d(k);
                square([split_y, shelf_h]);
            }
            intersection() {
                for (k = [0 : levels - 1]) level_frame_2d(k, seam_drop);
                translate([split_y, 0]) square([shelf_d, shelf_h]);
            }
        }
    }
}

// Screw hole through the left wall at [y, z]. csk is -1 for a head on the
// inside face, 1 for a head on the outside face.
module wall_hole(p, csk) {
    depth = (csk_d - screw_d) / 2;
    translate([-lane_w / 2 - wall_t, p[0], p[1]]) rotate([0, 90, 0]) {
        translate([0, 0, -eps]) cylinder(d = screw_d, h = wall_t + 2 * eps);
        if (csk < 0) translate([0, 0, wall_t - depth]) cylinder(d1 = screw_d, d2 = csk_d, h = depth + eps);
        else translate([0, 0, -eps]) cylinder(d1 = csk_d, d2 = screw_d, h = depth + eps);
    }
}

function strap_holes() = concat(
    [for (y = under_ys) [y + strap_w / 2, tab_screw_z]],
    [for (y = over_ys) [y + strap_w / 2, wall_top + strap_t - tab_screw_z]]
);
function tie_holes() = concat(
    [for (z = tie_zs, s = [-1, 1]) [wall_back - tie_d / 2, z + s * tie_screw / 2]],
    [for (s = [-1, 1]) [under_tie_y + tie_h / 2 + s * tie_screw / 2, tie_d / 2]]
);

// Bow-tie outline, waist on the seam, grown by d on every side.
module key_2d(d = 0) {
    offset(delta = d) polygon([
        [-key_end / 2, -key_half], [key_end / 2, -key_half], [key_neck / 2, 0],
        [key_end / 2, key_half], [-key_end / 2, key_half], [-key_neck / 2, 0]
    ]);
}

// Everything cut from the left wall.
module wall_cuts() {
    xo = -lane_w / 2 - wall_t;
    for (p = strap_holes()) wall_hole(p, -1);
    for (p = tie_holes()) wall_hole(p, 1);
    // strap tabs, open to the outer face; the straps also pass under the wall
    for (y = under_ys) {
        translate([xo - eps, y - fit, -eps]) cube([tab_pocket + eps, strap_w + 2 * fit, tab_h + fit + eps]);
        translate([xo - eps, y - fit, -eps]) cube([wall_t + 2 * eps, strap_w + 2 * fit, strap_t + fit + eps]);
    }
    for (y = over_ys)
        translate([xo - eps, y - fit, wall_top + strap_t - tab_h - fit]) cube([tab_pocket + eps, strap_w + 2 * fit, tab_h]);
    // bolts through the two posts of the vertical seam
    for (z = bolt_zs) translate([xo + wall_t / 2, split_y - frame_w - 1, z]) rotate([-90, 0, 0]) cylinder(d = screw_d, h = 2 * frame_w + 2);
    // key pockets, with the mouth eased for first-layer squash
    for (y = key_ys) {
        translate([0, y, split_z]) yz(xo - eps, xo + key_depth) key_2d(key_fit);
        translate([0, y, split_z]) yz(xo - eps, xo + 0.4) key_2d(key_fit + 0.3);
    }
    // broken inside edges at the vertical seam
    translate([-lane_w / 2, split_y, -1]) rotate([0, 0, 45])
        translate([-edge_break * sqrt(2) / 2, -edge_break * sqrt(2) / 2, 0]) cube([edge_break * sqrt(2), edge_break * sqrt(2), shelf_h]);
}

// Ridge along the horizontal seam, 45-degree sides so it prints flat unsupported.
module seam_ridge(h) {
    translate([-lane_w / 2 - wall_t / 2, wall_front, split_z]) rotate([-90, 0, 0])
        linear_extrude(wall_back - wall_front) polygon([[-h, 0.5], [-h, 0], [0, -h], [h, 0], [h, 0.5]]);
}

// The whole left wall as installed: inner face at x = -lane_w / 2, ribs towards +X.
module wall_left() {
    xo = -lane_w / 2 - wall_t;
    xr = -lane_w / 2 + ledge_w;
    big = 2 * (shelf_d + shelf_h);
    union() {
        yz(xo, -lane_w / 2) wall_frame_2d();
        // ledges, bumps and back stops rise from the bed through the wall
        intersection() {
            yz(xo, xr) for (k = [0 : levels - 1]) level_ribs_2d(k);
            translate([-big / 2, -big, 0]) cube([big, big + split_y, big]);
        }
        intersection() {
            yz(xo, xr) for (k = [0 : levels - 1]) level_ribs_2d(k, seam_drop);
            translate([-big / 2, split_y, 0]) cube([big, big, big]);
        }
    }
}

// One quarter of the left wall as installed. back and upper are 0 or 1.
module wall_panel(back, upper) {
    big = 2 * (shelf_d + shelf_h);
    y0 = back ? split_y + seam_gap : split_y - seam_gap - big;
    difference() {
        union() {
            intersection() {
                wall_left();
                translate([-big / 2, y0, upper ? split_z + seam_gap : split_z - seam_gap - big]) cube([big, big, big]);
            }
            if (!upper) intersection() {
                seam_ridge(ridge_h);
                translate([-big / 2, y0, 0]) cube([big, big, big]);
            }
        }
        if (upper) seam_ridge(ridge_h + ridge_fit);
        wall_cuts();
    }
}

// A panel laid flat for printing: outer face on the bed, ribs up. side is -1 (left) or 1 (right).
module print_panel(side, back, upper) {
    translate([0, 0, lane_w / 2 + wall_t])
        if (side < 0) rotate([0, -90, 0]) wall_panel(back, upper);
        else rotate([0, 90, 0]) mirror([1, 0, 0]) wall_panel(back, upper);
}

// Printed flat. Pressed in from outside; sits just below the wall's outer face.
module can_dispenser_key() {
    linear_extrude(key_depth - 0.2) offset(r = 0.4) offset(delta = -0.4) key_2d();
}

// Printed as modelled: strap on the bed, tabs up. The tabs sit in pockets in the walls' outer faces.
module can_dispenser_strap() {
    w_in = lane_w + 2 * (wall_t - tab_pocket + fit);
    difference() {
        union() {
            translate([-w_in / 2 - tab_t, 0, 0]) cube([w_in + 2 * tab_t, strap_w, strap_t]);
            for (s = [-1, 1])
                translate([s * (w_in / 2 + tab_t / 2) - tab_t / 2, 0, 0]) cube([tab_t, strap_w, tab_h]);
        }
        for (s = [-1, 1]) translate([s * w_in / 2, strap_w / 2, tab_screw_z]) rotate([0, s * 90, 0]) {
            translate([0, 0, -eps]) cylinder(d = screw_d, h = tab_t + 2 * eps);
            translate([0, 0, tab_t - tab_nut_t]) cylinder(d = nut_af / cos(30), h = tab_nut_t + eps, $fn = 6);
        }
    }
}

// Printed as modelled: flat on its back, nut slots open upwards.
module can_dispenser_back_tie() {
    tie_l = lane_w - 2 * fit;
    difference() {
        translate([-tie_l / 2, 0, 0]) cube([tie_l, tie_h, tie_d]);
        translate([-tie_l / 2 + 20, tie_rail, -eps]) cube([tie_l - 40, tie_h - 2 * tie_rail, tie_d + 2 * eps]);
        for (s = [-1, 1], dy = [-tie_screw / 2, tie_screw / 2])
            translate([s * tie_l / 2, tie_h / 2 + dy, tie_d / 2]) {
                rotate([0, -s * 90, 0]) translate([0, 0, -eps]) cylinder(d = screw_d, h = 12);
                translate([-s * nut_inset - nut_t / 2, -nut_af / 2, -nut_af / 2]) cube([nut_t, nut_af, tie_d]);
            }
    }
}

// Tin i (0 = front) of level k, drawn slightly small so it stays a separate body.
module tin(k, i) {
    dz = i * tin_d * cos(ramp_deg) + y_c0 > split_y ? seam_drop : 0;
    translate([-tin_l / 2,
               y_c0 + i * tin_d * cos(ramp_deg) - tin_r * sin(ramp_deg),
               line_z(k, y_c0) + i * tin_d * sin(ramp_deg) + tin_r * cos(ramp_deg) + dz])
        rotate([0, 90, 0]) {
            cylinder(d = tin_body_d - 0.6, h = tin_l);
            for (x = [0, tin_l - tin_rim_w]) translate([0, 0, x]) cylinder(d = tin_d - 0.6, h = tin_rim_w);
        }
}

module left_side_parts() {
    for (back = [0, 1], upper = [0, 1]) wall_panel(back, upper);
    for (y = key_ys) translate([-lane_w / 2 - wall_t + 0.1, y, split_z]) rotate([90, 0, 90]) can_dispenser_key();
}

module can_dispenser_assembly() {
    left_side_parts();
    mirror([1, 0, 0]) left_side_parts();
    for (y = under_ys) translate([0, y, 0]) can_dispenser_strap();
    for (y = over_ys) translate([0, y + strap_w, wall_top + strap_t]) rotate([180, 0, 0]) can_dispenser_strap();
    translate([0, under_tie_y, 0]) can_dispenser_back_tie();
    for (z = tie_zs) translate([0, wall_back - tie_d, z + tie_h / 2]) rotate([-90, 0, 0]) can_dispenser_back_tie();
    for (k = [0 : levels - 1], i = [0 : tins_deep - 1]) tin(k, i);
}
