// =====================================
// Magnetic tile tray
// Open-top tray that stores a set of magnetic building tiles as flat stacks,
// one shaped well per stack, with insert-holding window openings in its walls.
// The side walls step down to the front wall's height over the front row.
// =====================================
// Parts:
//   magnetic_tile_tray        -> magnetic_tile_tray.stl         (the tray)
//   magnetic_tile_window_test -> magnetic_tile_window_test.stl  (one wall unit, to tune the insert fit)
//   magnetic_tile_well_test   -> magnetic_tile_well_test.stl    (floorless slice, to check every well fit)
//
// Orientation: Z-up, floor on the bed, printed as modelled without supports.
// Origin is the interior front-left corner at bed level; X runs left to right,
// Y front to back. Cells are (column, row), row 0 at the low front wall.
//
// Well layout (3 x 3 cells):
//   row 2 (back):   square        | square      | square
//   row 1 (middle): right isosceles | equilateral | rectangle
//   row 0 (front):  square        | tall triangle across two cells

$fn = 64;

// ---- Tiles (mm) ----
tile_sq        = 74.87;  // square edge (caliper); also the equilateral edge and the right-isosceles legs
tile_rect_w    = 37.33;  // rectangle width (caliper); its length is tile_sq
tile_tall_h    = 145.0;  // tall triangle: base (tile_sq) to apex. Photo estimate: equal sides of 2 x tile_sq
tile_tall_apex = 0.5;    // apex position across the base: 0.5 = isosceles, 0 = right triangle

// ---- Loose window inserts (mm) ----
insert_w   = 49.82;  // insert outside width (caliper); the real frame opening is 49.96
window_fit = 0.15;   // total clearance added to insert_w for the wall openings (friction fit)

// ---- Tray (mm) ----
well_clear  = 0.75;     // gap around every tile outline
wall_t      = 6;        // outer wall thickness, about one tile thick so an insert sits flush
divider_t   = 2.4;      // dividers and well ribs
floor_t     = 2.4;
grid_cols   = 3;        // wall units across (X)
grid_rows   = 3;        // wall units deep (Y)
unit_h      = tile_sq;  // height of one wall unit
back_units  = 2;        // height of the back wall and of the side walls behind the front row, in units
front_units = 1;        // height of the front wall and of the side walls over the front row, in units
divider_h   = unit_h;   // dividers and ribs outside the back row, above the floor
finger_w    = 22;       // finger slot width
rib_frac    = 0.8;      // how far a triangle rib runs from the base corner towards the apex
corner_r    = 3;        // outer corner radius
step_r      = 20;       // rounding of the side walls' exposed top front corner
step_fillet_r = 5;      // fillet in the inside corner of the step (0 = none)
bed_limit   = 250;      // usable bed edge
test_foot_d = 30;       // window test piece: depth of its foot
well_test_h = 5;        // well test piece: height of the floorless slice
eps         = 0.01;

// ---- Derived ----
cell     = tile_sq + 2 * well_clear;                        // well cell, inside
pitch    = cell + divider_t;                                // wall unit width
in_x     = grid_cols * cell + (grid_cols - 1) * divider_t;  // interior
in_y     = grid_rows * cell + (grid_rows - 1) * divider_t;
out_x    = in_x + 2 * wall_t;
out_y    = in_y + 2 * wall_t;
window_w = insert_w + window_fit;
tall_run = 2 * cell + divider_t;                            // length of the two-cell tall well
rib_off  = well_clear + divider_t / 2;                      // tile edge to rib centreline
eq_h     = tile_sq * sqrt(3) / 2;
back_divider_h = back_units * unit_h;                       // walls around the back-row wells, flush with the back wall
step_y      = pitch - divider_t / 2;                        // side walls step up here, midway between windows
corner_dy   = pitch + cell / 2 - window_w / 2 - step_y;     // wall in front of the window behind the step
corner_dz   = unit_h / 2 - window_w / 2;                    // wall above that window
// Wall left between the rounded step corner and the nearest window corner.
corner_reff = max(step_r, min(corner_dy, corner_dz));
corner_wall = corner_reff - sqrt(max(corner_reff - corner_dy, 0) * max(corner_reff - corner_dy, 0) + max(corner_reff - corner_dz, 0) * max(corner_reff - corner_dz, 0));

assert(grid_cols == 3 && grid_rows == 3, "the well layout is defined for a 3 x 3 grid");
assert(out_x <= bed_limit && out_y <= bed_limit, "tray does not fit the bed");
assert(front_units >= 1 && front_units <= back_units, "front wall must be 1 unit or more and no higher than the back");
assert(tile_tall_h + 2 * well_clear <= tall_run, "tall triangle is longer than its two-cell well");
assert(tile_tall_apex >= 0 && tile_tall_apex <= 1, "tall triangle apex must lie over its base");
assert(tile_rect_w + 2 * well_clear + divider_t + 18 <= cell, "no finger room behind the rectangle well");
assert(unit_h / 2 - window_w / 2 >= 3, "too little wall above a window");
assert(pitch - window_w >= 10, "too little wall between windows");
assert(step_r >= 0 && corner_wall >= 8, "too little wall between the rounded step corner and the window");
assert(step_fillet_r >= 0 && step_fillet_r <= 10, "step fillet must be 0 to 10");
assert(well_test_h > 0 && well_test_h <= unit_h / 2 - window_w / 2 - 1, "well test slice must stay below the window sills");

// ---- Helpers ----
function _perp(e) = [e[1], -e[0]] / norm(e);
// Unit normal of edge a-b pointing away from the triangle's third vertex c.
function _out(a, b, c) = let (n = _perp(b - a)) (n * (c - a) > 0) ? -n : n;

module rounded_prism(x, y, h, r) {
    linear_extrude(h) offset(r = r) offset(delta = -r) square([x, y]);
}

// Upright rib between two XY points, standing on the floor.
module rib(a, b) {
    translate([0, 0, floor_t - eps]) linear_extrude(divider_h + eps) hull() {
        translate(a) circle(d = divider_t);
        translate(b) circle(d = divider_t);
    }
}

// Rib outside tile edge a-b (third vertex c), from fraction f0 to f1 of the edge.
module edge_rib(a, b, c, f0 = 0, f1 = 1) {
    n = _out(a, b, c) * rib_off;
    rib(a + (b - a) * f0 + n, a + (b - a) * f1 + n);
}

module at_cell(col, row) {
    translate([col * pitch, row * pitch, 0]) children();
}

// ---- Shell ----
module tray_shell() {
    h_back  = floor_t + back_units * unit_h;
    h_front = floor_t + front_units * unit_h;
    stepped = back_units > front_units;
    difference() {
        translate([-wall_t, -wall_t, 0]) rounded_prism(out_x, out_y, h_back, corner_r);
        translate([0, 0, floor_t]) cube([in_x, in_y, h_back]);
        // Lower the front wall and the side walls over the front row.
        translate([-wall_t - eps, -wall_t - eps, h_front])
            cube([out_x + 2 * eps, wall_t + eps + step_y, h_back]);
        // Round the exposed top front corner of the taller side walls.
        if (stepped && step_r > 0)
            translate([-wall_t - eps, 0, 0]) rotate([90, 0, 90]) linear_extrude(out_x + 2 * eps) difference() {
                translate([step_y - eps, h_back - step_r]) square([step_r + eps, step_r + eps]);
                translate([step_y + step_r, h_back - step_r]) circle(r = step_r);
            }
    }
    // Fillet the inside corner where each side wall steps up.
    if (stepped && step_fillet_r > 0)
        for (x = [-wall_t, in_x])
            translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(wall_t) difference() {
                translate([step_y - step_fillet_r, h_front - eps]) square([step_fillet_r + eps, step_fillet_r + eps]);
                translate([step_y - step_fillet_r, h_front + step_fillet_r]) circle(r = step_fillet_r);
            }
}

// ---- Windows ----
// Opening profile in the wall plane (X along the wall, Y up), centred on the
// insert: a plain square with sharp corners. Its top is a flat bridge printed
// without supports; an insert is gripped by the two upright sides and rests on
// the sill, and a sagging bridge can touch its top edge.
module window_profile() {
    square([window_w, window_w], center = true);
}

// Cut through a wall whose inner face is the plane y = 0, wall towards -y.
module window_cut(along, level) {
    translate([along, eps, floor_t + (level + 0.5) * unit_h])
        rotate([90, 0, 0]) linear_extrude(wall_t + 2 * eps) window_profile();
}

module wall_windows() {
    for (k = [0 : grid_cols - 1]) {
        for (m = [0 : front_units - 1]) window_cut(k * pitch + cell / 2, m);               // front
        for (m = [0 : back_units - 1])
            translate([in_x, in_y, 0]) rotate([0, 0, 180]) window_cut(k * pitch + cell / 2, m);  // back
    }
    // Sides, k = row from the front; row 0 is only as high as the front wall.
    // The left wall's local axis runs from the back.
    for (k = [0 : grid_rows - 1])
        for (m = [0 : (k == 0 ? front_units : back_units) - 1]) {
            translate([0, in_y, 0]) rotate([0, 0, -90]) window_cut((grid_rows - 1 - k) * pitch + cell / 2, m);  // left
            translate([in_x, 0, 0]) rotate([0, 0, 90]) window_cut(k * pitch + cell / 2, m);                     // right
        }
}

// ---- Wells ----
// Ends run eps into the outer walls so the union never relies on touching faces.
module grid_dividers() {
    translate([0, 0, floor_t - eps]) {
        // Front-to-back dividers; the one between columns 1 and 2 starts behind the tall well.
        translate([cell, -eps, 0]) cube([divider_t, in_y + 2 * eps, divider_h + eps]);
        translate([pitch + cell, cell, 0]) cube([divider_t, in_y - cell + eps, divider_h + eps]);
        // Between the back-row wells they rise to the back wall's height.
        for (x = [cell, pitch + cell])
            translate([x, (grid_rows - 1) * pitch - divider_t, 0])
                cube([divider_t, cell + divider_t + eps, back_divider_h + eps]);
        // Left-to-right dividers; the one along the front of the back row is also full height.
        for (j = [1 : grid_rows - 1])
            translate([-eps, j * pitch - divider_t, 0])
                cube([in_x + 2 * eps, divider_t, (j == grid_rows - 1 ? back_divider_h : divider_h) + eps]);
    }
}

// Right isosceles: right angle front-left, free pocket back-right.
module iso_well() {
    a = [well_clear + tile_sq, well_clear];
    b = [well_clear, well_clear + tile_sq];
    c = [well_clear, well_clear];
    g = (finger_w + divider_t) / 2 / norm(b - a);
    edge_rib(a, b, c, 0, 0.5 - g);
    edge_rib(a, b, c, 0.5 + g, 1);
}

// Equilateral: base to the front, free pockets in both back corners.
module eq_well() {
    p0 = [well_clear, well_clear];
    p1 = [well_clear + tile_sq, well_clear];
    p2 = [cell / 2, well_clear + eq_h];
    edge_rib(p0, p2, p1, 0, rib_frac);
    edge_rib(p1, p2, p0, 0, rib_frac);
}

// Rectangle: lying along the front of its cell, free pocket behind it. Each rib
// centreline ends on the cell boundary, so its round end is buried in the
// divider or wall; the part inside the side window is cut away with the window.
module rect_well() {
    y = 2 * well_clear + tile_rect_w + divider_t / 2;
    rib([0, y], [(cell - finger_w - divider_t) / 2, y]);
    rib([(cell + finger_w + divider_t) / 2, y], [cell, y]);
}

// Tall triangle: base against the right wall, apex towards the front-left square.
module tall_well() {
    q0 = [tall_run - well_clear, well_clear];
    q1 = [tall_run - well_clear, well_clear + tile_sq];
    q2 = [tall_run - well_clear - tile_tall_h, well_clear + tile_sq * tile_tall_apex];
    edge_rib(q0, q2, q1, 0, rib_frac);
    edge_rib(q1, q2, q0, 0, rib_frac);
}

module well_ribs() {
    at_cell(0, 1) iso_well();
    at_cell(1, 1) eq_well();
    at_cell(2, 1) rect_well();
    at_cell(1, 0) tall_well();
}

// Slot through the back row's full-height front divider (behind `row`), centred
// at local x and open at the top.
module slot_y(col, row, x) {
    at_cell(col, row) translate([x - finger_w / 2, cell - eps, floor_t])
        cube([finger_w, divider_t + 2 * eps, back_divider_h + 1]);
}

// Slot through a front-to-back divider (right of `col`), centred at local y.
module slot_x(col, row, y) {
    at_cell(col, row) translate([cell - eps, y - finger_w / 2, floor_t])
        cube([divider_t + 2 * eps, finger_w, divider_h + 1]);
}

// One slot per square well, each opening onto a neighbouring well's free pocket.
module finger_slots() {
    slot_y(0, 1, cell * 0.7);   // back-left square, onto the right-isosceles pocket
    slot_y(1, 1, cell * 0.2);   // back-centre square, onto the equilateral's corner pocket
    slot_y(2, 1, cell * 0.5);   // back-right square, onto the pocket behind the rectangle
    slot_x(0, 0, cell * (tile_tall_apex <= 0.5 ? 0.75 : 0.25));  // front-left square, onto the tall triangle's pocket
}

// ---- Parts ----
// Windows and slots are cut last, so a rib end buried in a wall never blocks a window.
module magnetic_tile_tray() {
    difference() {
        union() {
            tray_shell();
            grid_dividers();
            well_ribs();
        }
        wall_windows();
        finger_slots();
    }
}

// One wall unit standing on a foot, printed upright like the tray wall so the
// bridge and the friction fit match the real thing.
module magnetic_tile_window_test() {
    difference() {
        union() {
            cube([pitch, test_foot_d, floor_t]);
            translate([0, -wall_t, 0]) cube([pitch, wall_t, floor_t + unit_h]);
        }
        window_cut(pitch / 2, 0);
    }
}

// Floorless slice of the tray's wells, to check every tile fit with little
// plastic. Cut from the tray itself so the wells cannot differ from the real
// ones; it starts eps above the floor so no sliver of floor survives.
module magnetic_tile_well_test() {
    z = floor_t + eps;
    translate([0, 0, -z]) intersection() {
        magnetic_tile_tray();
        translate([-wall_t - eps, -wall_t - eps, z])
            cube([out_x + 2 * eps, out_y + 2 * eps, well_test_h]);
    }
}
