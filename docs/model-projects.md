# Model Projects

**Depth: Reference.** Read this when you're adding or editing a specific
model and need its file table, geometry conventions, coordinate system, or
parameters — or need a pattern shared across projects (bed-splitting,
interlocking seams, connection systems). For repo-wide architecture, CI, or
viewer questions, read [OVERVIEW.md](OVERVIEW.md) instead.

Product requirements: [product/printable-models.md](product/printable-models.md)
([enclosures](product/electronics-enclosures.md),
[household](product/household-and-storage.md),
[planned builds](product/planned-builds.md))

Detailed per-project reference: files, geometry conventions, and key
parameters for every model directory. See [OVERVIEW.md](OVERVIEW.md) for
repository-wide architecture and patterns.

## Cross-project patterns

Patterns shared by more than one model project. Per-project sections below
link back here instead of repeating the derivation.

### Bed-Splitting Pattern for Oversized Parts (nz-ski-fields, drawer-organiser)

When a printable part's footprint exceeds a target print bed, the module that
builds it takes a `split_parts`/`part_index`-style pair of parameters and
returns one re-centred slice via `intersection()` with a keep-box, rather than
shipping the oversized geometry as-is. `drawer-organiser` is the fullest
example: `bin_part()` splits a bin into equal pieces at cell boundaries (`gx`
must be evenly divisible by `parts`), while `container_part()` splits a
container using `floor(i*n/parts)`, so an odd cell count splits unevenly at a
real boundary instead of through the middle of a base pad; both run the outer
bound of the first/last slice well past the nominal edge to avoid a coincident
CGAL face at an unflared wall. Every whole-container renderable keeps
`split_parts`/`part_index` in its customizer manifest for arbitrary bed sizes,
and its default STL download is still the whole, unsplit shape.

For the container sizes that actually exceed the A1's 250mm bed, though, the
project ships **dedicated piece renderables** (e.g.
`drawer_container_left_front.scad` / `_back.scad`) rather than relying on
end users to run the customizer. These call the lower-level
`container_slice(gx, gy, h, wall_t, floor_t, ..., c0, c1)` — added in issue
#319 by factoring it out of `container_part()`, which now just computes
`floor(i*n/parts)` boundaries and delegates to it — with an explicit cell
range instead of an even split. The boundaries are hand-picked to land
**offset from the baseplate tile seams underneath**, so a solid piece
straddles every grid join (stiffening the assembled floor) and the cut faces
of adjacent pieces meet over the middle of a single tile, keeping them flush
even unglued (issue #322); the left container is the sole exception, since
its 10-cell depth only yields two ≤5-cell pieces by cutting at the seam
itself, and two pieces were preferred over introducing a third cut. Printing
an oversized container means printing these named piece files directly (no
customizer needed) and gluing the cut faces (CA glue) with the baseplate
itself used as the alignment jig, since the mating pads/sockets hold the
pieces in register. Full detail, including the print/glue instructions per
part and the seam-offset cell tables, lives in
[#drawer-organiser](#drawer-organiser) below and `drawer-organiser/layout.md`.

### Interlocking Tile Seams (drawer-organiser)

Baseplate tiles that must butt together into a larger continuous floor use a
genderless barbed-tab seam: every tile carries tabs on its +X/+Y edges and the
matching notches on -X/-Y, so any tile mates with any other tile of the same
edge length — no separate male/female variants to track. Tabs sit at the
**centre of each cell** along an edge, not on the cell-junction corners; an
earlier version (issue #309) put them on the junctions because that looked
like the thickest run of material, but that material is only a thin rib and
also the sole thing joining the tile's perimeter rail to its body, so a notch
sized to hold the tab severed the rail and printed tiles fell apart. At a cell
centre the rail is backed by material running the full edge length, so a notch
there only removes a slot without detaching anything. The barb's shoulder is
perpendicular to the seam (not a dovetail or round jigsaw head, which either
cam out under load or leave almost no undercut in the ~2mm of available rail
depth), which also means tiles cannot be pressed together in-plane — a new
tile must be lowered vertically onto its already-placed neighbours so its tabs
drop straight into their slots. Clearance is applied to the tab/notch
**features only**, never to the tile's outer outline, because shrinking the
outline would drift the 42mm Gridfinity pitch across every seam past the
0.25mm pad-to-socket clearance and stop a seam-spanning bin from seating. Full
derivation and measured tolerances in `drawer-organiser/layout.md`.

### Cut-sheet DXF export (busy-board-enclosure)

A part made by a cut-to-size service instead of a printer (the busy board's
clear polycarbonate plate) stays modelled in OpenSCAD, which remains the
source. Its renderable carries a top-level `export_dxf = false;` line and
draws the unextruded 2D profile when that is true; the STL render ignores it,
and CI's "Export DXF cut profiles" step builds the file again with
`-D export_dxf=true` into `site/<name>.dxf` and the project zip (see
[ci-pipeline.md](ci-pipeline.md) step 6.1). Keep the profile unmirrored and
drawn from the side the service should read it from, and use only shapes it
can route and drill (circles and full-radius slots).

### adjustable-bracket/

Two interlocking pieces connected by an M5 bolt through an adjustment slot.
Adjustable span ~125–155 mm (center 140 mm). Hardware required: M5 bolt, nut,
washers.

| File | Role |
|------|------|
| `_adjustable_bracket.scad` | Shared library — parameters and modules for both pieces (no top-level geometry) |
| `piece_a.scad` | Renderable — wall piece with rounded head and adjustment slot |
| `piece_b.scad` | Renderable — bracket piece with U-channel hook |
| `piece_a.parameters.json` | In-browser customizer manifest for `piece_a` |
| `piece_b.parameters.json` | In-browser customizer manifest for `piece_b` |
| `meta.json` | Project metadata (description, tags, difficulty, hardware BOM) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |
| `bracket.md` | Design notes |
| `sketch.jpg` | Reference sketch |

### bench-dog-blank/

Flush plug for the countersunk 18mm bench dog holes in an 18mm plywood
workbench top (issue #393). A 45°-tapered head fills the top 2.5mm of the
countersink (26.5mm surface diameter) and a straight shaft fills the 18mm
bore below it.

| File | Role |
|------|------|
| `bench_dog_blank.scad` | Renderable — single self-contained file, no library split, no inter-file dependencies (same pattern as `sink-tray/tray_foot.scad`) |
| `bench_dog_blank.parameters.json` | In-browser customizer manifest (`hole_d`, `top_d`, `taper_depth`, `ply_thickness`, `clearance`) |
| `meta.json` | Project metadata (description, tags: workshop/workbench, difficulty: beginner, `printing_notes`) |

**Key parameters**: the head is modeled as two frustums plus a shaft, all
diametrically shrunk by `clearance` (0.3mm) for an easy push fit:
`top_d`→`head_base_d` (= `top_d - 2*taper_depth`) over `taper_depth`, then a
constant-diameter `shaft_d` (= `hole_d - clearance`) down to a small `lead_in`
insertion chamfer at the free end. Two `assert()`s guard customizer overrides:
`head_base_d - clearance >= shaft_d` (the taper can't pinch narrower than the
shaft) and a notch-reach check (below) against `shaft_d`.

**Removal feature — pliers grip recess.** The blanks can't be pushed out from
below (they sit flush in a countersink with nothing underneath to press
against), so the model has nothing standing proud of the bench surface;
instead two rectangular notches (`notch_w` 3.5mm × `notch_len` 7mm ×
`notch_depth` 3.5mm) are sunk into the top face, flanking a central 3mm
(`bar_w`) bar whose top stays flush with the bench. Needle-nose plier jaws
drop into the two notches and close on the bar to pull the blank straight
out — pliers must close on material, so a single notch alone gives them
nothing to grip; the bar between two notches is the minimal pliers-grippable
geometry (issue #393 maintainer feedback: "a small notch that a needle nose
plyers can catch might be the easiest"). `notch_reach` (the farthest corner
of a notch from center) is asserted `<= shaft_d/2 - 1.2` so the recess can
never breach the shaft wall.

**Print orientation and the `top_trim` fix.** The part is modeled top-face
down (bar sits on the bed; each notch is a blind pocket whose roof is a
trivial bridge), so it prints support-free as exported — `printing_notes`
says so explicitly. The first printed batch sat slightly proud of the bench
surface; PR #394 review fixed this by shaving `top_trim` (0.5mm) off the
head frustum's bed-side face rather than changing `taper_depth` or `top_d` —
`head_h` and `head_top_d` are derived from `top_trim` so the taper's slope is
preserved and only its trimmed tip changes.

**Measurement note (do not "fix"):** the four caliper measurements (⌀18 bore,
⌀26.5 top, 45°, 2.5mm) describe a head that is a 45° frustum over only the
top 2.5mm — ⌀26.5 at the surface down to ⌀21.5 at its base, then a step to
the ⌀18-nominal shaft — not a full ⌀26.5→⌀18 cone (which would be 4.25mm
deep). A full-depth cone could bind and sit proud in a shallower countersink;
the shaft-plus-shallow-taper shape seats flush on any true 45° countersink at
least 2.5mm deep.

### bin-foot-opener/

Toe-operated pull for a pull-out kitchen bin drawer front. The part is a
single support-free `linear_extrude()` of one side profile: fixing plate up
the drawer's inside face, a short base under the bottom edge, and a recessed
toe lip dropping at the front. The lip is intentionally tucked behind the
visible front face rather than sitting flush with it.

| File | Role |
|------|------|
| `bin_foot_pull.scad` | Renderable — self-contained single-profile extrusion, no library split and no dependency graph |
| `bin_foot_pull.parameters.json` | In-browser customizer manifest (`base_run`, `rear_t`, `relief_h`, `relief_t`, `rear_h`, `base_t`, `lip_t`, `lip_h`, `web_drop`, `width`, `screw_holes`) |
| `meta.json` | Project metadata (description, tags: kitchen/household/accessibility, difficulty: intermediate, hardware BOM, `printing_notes`) |

**Coordinate system and print orientation**: `x` runs through the panel,
`x = 0` is the panel's back face and `+x` points into the room; `y` is in-use
up, `y = 0` at the panel's bottom edge; the extrusion runs along
`+z = width`. Like `scanning-rig/phone_stand.scad`, the model is authored in
its print orientation directly, so the exported STL is both support-free and
viewer-sensible with no top-level viewer-rotation hack.

**Recessed lip is a requirement.** `base_run` defaults to 15mm and the source
comment explicitly says it must not exceed the real panel thickness. The owner
measured one drawer front at 22mm during the first pass, but the shipped model
deliberately moved away from "run the base all the way to the front face":
keeping the lip recessed is the point. Do not extend the base to the outer
face unless the requirement itself changes.

**Web instead of end gussets**: the stiffener is one full-width triangular web
at the base/lip corner, not two side gussets. That is not an aesthetic choice:
in the chosen print orientation one end gusset would be a horizontal island
floating in mid-air. `web_run` is therefore clamped from `web_drop` rather than
asserted, so thin-panel customizer values simply shrink the web instead of
breaking the model.

**Fastener pattern**: with `screw_holes = true`, `screw_cuts()` bores a 2×2
grid of clearance holes through the fixing plate. Row placement is derived,
not fixed: both rows must land in the full-thickness plate above the relief
ramp (see below) and clear the top edge, which is why `rear_h` defaults to
60mm and the manifest floor is 57mm — below that the top-row assert fails.
`screw_holes = false` is the intended VHB-tape variant, not just a debugging
switch.

**Relieved contact band (issue #492).** The owner reported that a uniform
4mm-thick fixing plate held the drawer front proud of its neighbors when
closed, and pinned down why: only the bottom 22mm of the drawer face actually
touches the front edge of the cabinet's bottom panel, and the screw heads
back onto nothing (there is no cabinet material behind them at that height),
so the countersink was dead weight that had been the only thing forcing
`rear_t >= 3.5`. The fix is not a uniformly thinner plate — it is a relieved
band: the plate is thinned to `relief_t` (1.6mm default) over its bottom
`relief_h` (22mm default), the part of `profile()`'s `back_face` that meets
the cabinet's bottom panel, and stays full `rear_t` (4mm) above that —
`relief_top` — for stiffness and screw purchase. Screw holes are no longer
countersunk at all: the heads bear directly on the plate face above the
relief band, and `screw_y_lo`/`screw_y_hi` are derived from `relief_top` so
they always land in the full-thickness region regardless of `relief_h`.
Setting `relief_h = 0` collapses `back_face` to an empty list and reproduces
the pre-#492 uniform-thickness profile byte-for-byte.

### blast-gate/

Inline sliding blast gate for 51mm OD PVC workshop vacuum lines. A sliding
blade controls airflow to dust-collection branches; a mounting plate with
four screw holes (M4/#8 clearance) mounts the gate to shop walls or fixtures.
Related model: `vacuum-hose`.

| File | Role |
|------|------|
| `_blast_gate.scad` | Shared library — all parameters and modules (`socket_stub`, `body_block`, `gate_blade`, `mount_plate`, `gate_body`) — no top-level geometry |
| `gate_body.scad` | Renderable — housing with two pipe sockets and mounting plate |
| `gate_blade.scad` | Renderable — sliding blade with grip handle |
| `gate_assembly.scad` | Renderable — assembly preview (blade in fully-closed position), oriented for web viewer |
| `gate_body.parameters.json` | In-browser customizer manifest for `gate_body` |
| `gate_blade.parameters.json` | In-browser customizer manifest for `gate_blade` |
| `meta.json` | Project metadata (v1.1.1, difficulty: intermediate, relatedModels: vacuum-hose) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Coordinate system**: pipe axis = Z, blade slides along X (positive X = open).
Body is centered at origin along both axes; the gate slot is an open through-cut
at `z = ±slot_h/2` spanning the full body depth in X. Socket stubs extend at
`±body_h/2` along Z. The mounting plate sits on the `+X` (closed/blade-out) face.

**Key parameters** (all in `_blast_gate.scad`):
- `pvc_od = 51` — pipe outer diameter (widened 1mm from 50mm nominal for slip fit)
- `socket_clearance = 0.4` — diametral slip-fit clearance
- `socket_length = 25` — pipe insertion depth per side
- `bore_d = socket_id` — internal flow bore matches socket bore for unrestricted airflow
- `gate_thickness = 3`, `slot_h = 3.4` — blade thickness with 0.4mm clearance in slot
- Mount plate: `mount_plate_t = 4`, `mount_hole_d = 4`, four corner holes at `mount_hole_inset = 5` from edges
- `catch_notch_depth = 0.8`, `catch_notch_width = 3.0` — small recesses cut into inner Y-walls at the fully-closed blade position; keeps ≥1 mm of wall remaining (`y_rail = 2mm` per side)
- `catch_bump_h = catch_notch_depth - 0.1` — matching protrusions on the blade leading edge; 0.1 mm clearance at the notch far wall so the blade snaps in and resists vibration-driven opening

### busy-board-enclosure/

Housing for the busy board PCB v2.0 and v3.0, a child's toy
(St-John-Software/electronics, `hardware/busy-board/` and
`hardware/busy-board-v3/`; dimensions from `docs/busy-board/PCB.md` and
`docs/busy-board-v3/PCB.md` "Mechanical and enclosure", safety rules from
`docs/busy-board/README.md` "Child-safety rules"). v3's board is seen through
a 3 mm clear polycarbonate plate that carries every control; v2's sits behind
an opaque printed plate whose LED windows are closed skins; a black printed
frame holds either plate; the black tray closes the back, stands the board on
standoffs and holds the LiFePO4 pack, its PCM and the USB-C charger; the
door closes the pack compartment with a screw.

| File | Role |
|------|------|
| `_busy_board_enclosure.scad` | Shared library — `$fn = 64`, all parameters, the assert stack and modules (`rbox`, `edge_post`, `rounded_slab`, `insert_hole`, `csk_hole`, `plate_profile`, `busy_board_plate`, `board_box`, `printed_plate_back`, `printed_plate_cuts`, `printed_plate_body`, `busy_board_plate_printed`, `busy_board_plate_coupon`, `car_slot_cut`, `led_bar`, `busy_board_led_bar_long`, `busy_board_led_bar_side`, `busy_board_led_ring`, `led_holder`, `busy_board_led_holders`, `busy_board_window_retainer`, `frame_window`, `frame_body`, `busy_board_frame`, `battery_compartment`, `battery_door_cuts`, `pcm_pocket`, `usb_housing`, `charger_cradle`, `usb_pocket_cuts`, `busy_board_tray`, `busy_board_battery_door`); no top-level geometry |
| `busy_board_frame.scad` | Renderable — black frame: a lip over the plate's outer 4 mm with a rounded window edge, the plate rebate, the locating lip and eight tray posts with inserts; prints play face down, no supports |
| `busy_board_plate.scad` | Renderable — the v3 clear plate, play face down (STL for viewing only); with `-D export_dxf=true` the 2D cut sheet `busy_board_plate.dxf`, the only DXF the project exports |
| `busy_board_plate_v2.scad` | Renderable — v2's opaque printed plate (`board_v3 = false`, no manifest, no DXF), play face down: 5 mm slab, 3 mm seats, ribs, a 5.2 mm captive hole per 5 mm LED, bar baffles, the DS1 opening and pane pocket, the 19.3 mm PWR hole for the mushroom pushbutton |
| `busy_board_plate_v2_coupon.scad` | Renderable — test coupon cut from the v2 printed plate (board x 22-85, y 100-166): a toggle seat, a pot seat, the D71, D72 and D78 LED holes and bar windows; no manifest |
| `busy_board_led_bar_long.scad` | Renderable — v2 LED carrier for D1-D8 with an eyelet round H2 (print two; the second, turned half a turn, carries D15-D22 on H7); PETG, flat; no manifest |
| `busy_board_led_bar_side.scad` | Renderable — v2 LED carrier for D23-D28 with an eyelet round H4 (print two; the second, turned over, carries D9-D14 on H5); no manifest |
| `busy_board_led_ring.scad` | Renderable — v2 annular carrier for the encoder ring D29-D40, one tangential lead slot per LED; no manifest |
| `busy_board_led_holders.scad` | Renderable — v2 plate of twelve single holders, D71-D80 plus two spares; no manifest |
| `busy_board_window_retainer.scad` | Renderable — v2's DS1 pane retainer, plate down with its clamping rim rising; four M3 x 6 screws into the plate's bosses; no manifest |
| `busy_board_tray.scad` | Renderable — back tray with eight PCB posts, the pack compartment and its rebated door opening, the PCM pocket, the CR-TL24 cradle over two charge-LED floor windows, the USB-C plug pocket in the left wall, eight countersunk post screws through the floor; prints floor down |
| `busy_board_battery_door.scad` | Renderable — flat door with two hook tabs and one countersunk screw; prints outer face down |
| `busy_board_frame.parameters.json` | Customizer manifest — `board_v3` (shared with the plate and tray), plate thickness, lip thickness, overlap and edge radius, and the parameters shared with the tray (`wall`, `corner_r`, `edge_r`, `inner_d`, `insert_hole_d`, `lip_clear`) |
| `busy_board_plate.parameters.json` | Customizer manifest — `board_v3`, plate thickness (shared with the frame), control holes (including `pwr_hole_d`, v2's 19.3 mm power hole), tab hole toggles, radii and diameters, the slide switch's screw pitch and hole, and the grille hole size |
| `busy_board_tray.parameters.json` | Customizer manifest — `board_v3`, shell, `lip_clear` (shared with the frame), cell holder size, PCM and charger size, charger seat height and USB-C pocket depth, and door fit (`floor_t`, `batt_l`, `batt_w`, `door_t`, `door_clear` are shared with the door) |
| `busy_board_battery_door.parameters.json` | Customizer manifest — door fit and hook tab thickness |
| `meta.json` | Project metadata (hero busy_board_plate_v2.stl), hardware BOM and printing notes |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Layout frame**: front view as the child sees it, X right, Y up, origin at
the board centre. `function bpos(p) = [p[0] - pcb_l/2, pcb_w/2 - p[1]]`
converts PCB.md's top-left-origin, Y-down coordinates, so every plate hole
and post is placed as `bpos(...)` of a PCB.md figure. `board_v3` (default
`true`) selects each board figure from a `v3_*` or `v2_*` list: the v3
board is 210 x 222 mm with four play buttons, the v2 board 222 mm square
with five; v3 trims 6 mm off each side, so its interior controls keep v2's
layout-frame positions. Every control passes through an Edge.Cuts cut-out
in the board, so the controls sit over the board rather than below it: the
encoder, power button, toggles and slide switch at the sides, three pots at
board y 140 and the play buttons at y 184 on a 38 mm pitch. `busy_board_frame()` and
`busy_board_plate()` mirror in X, because both are modelled play face down
and must read correctly once turned over; `plate_profile()` is the
unmirrored play-side view the DXF is cut from. The tray is seen from the
same side, so it uses the frame directly.

**v2 power**: v2's PWR is a 19 mm mushroom pushbutton (Switch Electronics
490321), so with `board_v3` off (`pwr_mushroom`) its plate hole is 19.3 mm
(`pwr_hole_d`) while every play hole stays 24.5 mm; v3's plate is unchanged.
`busy_board_plate.dxf` is the v3 cut sheet and the only DXF the build
exports; v2 prints its plate instead (below), so `busy_board_plate_v2.scad`
has no `export_dxf` line (generated outputs are not hand-edited).

**Clear plate and frame**: the plate is 213.4 x 225.4 mm for v3 (225.4 mm
square for v2) with R3 corners (`plate_l` and `plate_w`, each the board
side `+ 2 * (pcb_clear + post_gap) - 2 * plate_clear`), 0.4 mm inside the
frame's eight posts. It drops into a rebate behind the frame's 2.4 mm lip,
which overlaps it by 4 mm (`frame_overlap`), so the cut edge is never
reachable from the play side; the 205.4 x 217.4 mm (v2: 217.4 mm square)
window's play-side edge is
rounded to `lip_r` by hulls of stepped `rbox` slices, its lowest 45 degrees
a chamfer for the face-down first layer. The plate's openings are built as
`plate_circles` (`[centre, diameter, owner]`) and `plate_slots` and are only
the five button holes (v2: six), three pot and one encoder bushing, three toggle
bushings, their anti-rotation tab holes (pot Ø3.2 at `pot_lug_a`, toggle
Ø2.4 at 12 o'clock; the encoder has none by default because its drawing
shows no tab), the slide switch's two Ø2.4 screw holes and full-radius
slot, and seven 1.5 mm grille holes: no LED holes and no display windows.
UK services route and drill polycarbonate (laser cutting yellows it), so
openings are circles and slots only.

**v2 printed plate**: `busy_board_plate_printed()` keeps the clear plate's
outline and control holes (`pp_circles`: `plate_circles` less the toggle
tab holes) in a `plate_t = 5` slab of light PETG, play face at z=0 and the
board front at `board_z = panel_t + pcb_to_panel`; a height h above the
board is z = `board_z - h`. Pots, encoder and toggles sit in `seat_t = 3`
seats pocketed from the back, and each U215 tab in a blind keyway merged
with its bushing hole, `tab_skin_t` from the play face (`tgl_lug_through`
makes it a hole); the buttons, mushroom and slide switch (no spacers) take
the slab. The standoffs press on `panel_t` pads, so the frame rebate, tray
and board position are unchanged. Ribs (`v2_ribs`, board-frame segments
`rib_w` wide ending `rib_end` above the board) keep `rib_clear` from every
part in `v2_keepouts` (the KiCad courtyards of the connectors, U1, U2, J9,
F1, the TO-92s, the buzzer, pot lugs and slide switch) unless the part is
lower than the rib tip, and clear the LED carriers, control seats and nut
bodies (`pp_seats`), standoff pads and the DS1 retainer. Every 5 mm LED
(D1-D40, D71-D80) fills a `led_hole_d` hole in `pp_circles`, its flange
captive `led_plate_gap` behind the slab: it stands on a printed carrier
`car_h = 11.5` high (bars per ring row with an eyelet round the mid-side
standoff, an annulus for the encoder ring, single holders for D71-D80), so
its dome stands `led_poke = 2.1` proud of the play face and a press loads
the carrier and board, not the joints. Carriers keep `car_clear` from
`car_keepouts` (`v2_keepouts` with U2 as fitted, its module away from the
ring: `v2_u2_fit`), the seats, other standoffs, the DS1 retainer and the
baffles. Every bar LED sits under a `win_skin_t` skin in a `bar_win` cell
in a baffle; the tall parts' footprints are carved out of everything above
the slab. DS1 reads through
a `ds1_win` opening, chamfered on the play side and closed by a 58 x 25 mm
clear pane in a pocket behind it, clamped by `busy_board_window_retainer()`
on four boss inserts. The asserts (inside `if (!board_v3)`) check thickness
against each control's thread, opening count and `print_web` webs, LED
hole fit and flange captivity, carrier height, lead slots and leg length,
skins, rib, carrier, baffle and retainer clearances; `busy_board_plate.parameters.json`
exposes `board_v3`, so its `pot_lug_r` minimum, `pot_hole_d` maximum and
`slide_screw_pitch` maximum are the nearest values that pass them, pinned in
`scripts/test_busy_board_enclosure.py` with the rib- and carrier-clearance
mirrors.

**Board on standoffs**: eight M3 x 15 M-F nylon hex standoffs screw through
H1-H8 into 7 mm PCB posts on the tray floor (exactly `2 * pcb_keepout_r`,
with M3 inserts), so the board front sits `pcb_to_panel = 15` behind the
plate and the standoff tops press the plate into the frame lip. Nothing is
fixed through the plate's play face except the two slide-switch M2 pan-head
screws, which pass a 2 mm spacer and the switch's ears into nyloc nuts (an
owner-approved exception). `pcb_to_panel` clears the connector leads, which
leave their 10 mm housings upward, F1 (12 mm), U2 (11 mm), the buzzer
(9.5 mm), U1, J9 and DS1. `led_raise = 0` describes LEDs seated on the
board (v3's 5050s, 13.4 mm behind the plate); v2's 5 mm LEDs stand on the
printed carriers instead and poke through the printed plate. Controls are
panel-nut, tabbed or screwed parts, so pull and twist loads go into the
plate; their leads plug into the connector beside each cut-out. The build
asserts that each slide-switch screw clears every LED by `slide_nut_d/2 +
led_flange_d/2 + 0.5` and that `slide_screw_l - panel_t <= pcb_to_panel - 1`;
their fail cases are pinned in `scripts/test_busy_board_enclosure.py`.

**Play-face and plate checks**: every button bezel, knob, toggle face, the
slide slot, the buzzer grille and the two slide-screw pan heads
(`slide_head_d`) is listed in `face`, and each pair must stand 1 mm apart; the
frame-window check covers them too. This sets the customiser's
`slide_screw_pitch` minimum at 19. The clear-plate block asserts that the openings are
exactly the listed controls, tab holes, slide-switch screws and slot, and
grille holes; that grille holes are at most 2 mm (child-safety rule 8) and
every hole at least 1.5 mm; that webs between openings are at least 1.5 mm
(0.6 mm between a tab hole and its own bushing); that every face feature,
plate hole and LED flange is at least 1 mm inside the frame window; that
`frame_overlap >= 3` and the plate stands at least 0.3 mm inside the posts.
Every control body behind the plate (`controls`) must pass its board
cut-out and clear the PCB posts, tray posts and floor features, and each PCB
post must clear the floor features.

**Tray, pack and charger**: the cavity is the board plus 10.4 mm per
side for the board clearance and eight 8 mm posts (corners and mid-sides)
fused into the lip, so the outside is 235.6 x 247.6 mm for v3 (v2: 247.6 mm
square), asserted at most 250 mm for the A1's bed. The tray screws to the frame posts from the back with
countersunk M3 x 10, so no fixing is reachable from the play face. Three
14500 (AA-format) cell holders sit side by side in a walled compartment on
the tray floor behind the middle of the board, clear of every control
body; lips on all four wall tops keep them off the board's solder side,
and their leads leave through a notch in the -X wall toward the PCM pocket
(a low rim for the PCM on foam tape) and J1. The door sits in a rebate,
hooks two tabs under the floor at one end and takes one countersunk
M3 x 8 into an insert boss at the other, so the compartment needs a
screwdriver. The CR-TL24 slides component side down into a C-channel
cradle until its USB-C shell passes the end wall of a 16 x 10 x 20 mm plug
pocket in the left (-X) wall, so a plug's overmould sits flush with the
wall and the port is never on the play side; its charge LEDs show through
two 3 mm floor windows.

**Play-side rounding**: 6 mm plan corners; a 2 mm radius on the frame's
play-face edge and the tray's back edge, its lowest 45 degrees replaced by
a chamfer (`edge_post`) so the face-down first layer does not droop; the
`lip_r` round on the frame window edge. Frame, tray and door print in matte
black.

**Measured vs assumed**: board figures are PCB.md design values for v2.0 and v3.0;
the asserts tie them to the geometry. Part figures marked VERIFY in the
source are not yet measured: the arcade button depth, nut and switch reach,
the pot, encoder and toggle bushings and tab hole positions, the slide
switch slot, ear pitch and spacer height, the knob diameter, the cell
holder, PCM and CR-TL24 outlines, the charger's seat height and LED
positions, and the USB-C plug overmould length. Whether the standoff stack
seats the plate flat, and the service's minimum hole size, are checked
with the parts in hand.

### can-dispenser/

Gravity-feed rack for tinned food: one column, one tin wide, of four sloping
levels six tins deep (24 standard UK 400 g tins) in a shelf opening 337 mm high
and 490 mm deep. Tins lie on their sides and bridge between ledges on two side
walls; there is no floor between levels. The concept follows the MakerWorld
"Canned Food Dispenser" by Ralph & Panda, listed as BY-NC-SA: the geometry here
is original, and its files must not be committed or traced.

| File | Role |
|------|------|
| `_can_dispenser.scad` | Shared library: parameters, layout asserts, wall geometry, joints and every part (no top-level geometry) |
| `can_dispenser_assembly.scad` | Renderable and hero: preview with 24 tins in place, not for printing |
| `can_dispenser_wall_{left,right}_{front,back}_{lower,upper}.scad` | Renderables: the eight wall panels, one of each per column |
| `can_dispenser_key.scad` | Renderable: bow-tie key for the horizontal seam, 8 per column |
| `can_dispenser_strap.scad` | Renderable: U strap tying the walls, 2 under and 2 over per column |
| `can_dispenser_back_tie.scad` | Renderable: cross bar, 4 behind the tins and 1 under them per column |
| `*.parameters.json` | In-browser customizer manifests: the panels share one set of entries, the assembly adds `tin_l`, the strap and tie have `tin_l` only, the key has none |
| `meta.json` | Project metadata: credit, hardware per column, printing and assembly notes |
| `dependency-graph.md` | Auto-generated `include` graph |

**Coordinates.** As installed: shelf surface z = 0, X across the column
(centred), Y from the front tin's nose to the back. The left wall is drawn in
Y-Z and extruded along X from its outer face; the right wall is its mirror.
`print_panel()` lays a panel outer face down. Parts export in print
orientation, so there are no `mating_pairs`.

**Budget** for a 75 x 110 mm tin (sized on the rims, not the 73 mm body):

| Height | mm | Depth | mm |
|---|---|---|---|
| Shelf to bottom ledge (`base_h`) | 3.5 | Six tins | 450 |
| One tin | 75 | Slack behind the row (`run_spare`) | 6 |
| Three level pitches of 81.0 | 243.0 | Back stop | 3 |
| Fall at 2 degrees | 13.1 | Bay for the back ties | 9 |
| Seam step (`seam_drop`) | 0.4 | | |
| **Top of highest tin** | **335.0** | **Rack depth** | **468** |
| Spare under 337 | 2.0 | Spare in 490 | 22 |

`level_pitch` is derived: it takes whatever height is left, so a bigger tin
shrinks the gap between levels until an assert trips. The largest tin at four
levels in 337 mm is 75.3 mm across the rims; a larger one needs `levels = 3`.
`shelf_d` only feeds a fit assert, so it is a library parameter and not a
customizer one.

| Fit | Nominal | Clearance |
|---|---|---|
| Highest tin under the shelf above | 335.0 in 337 | 2.0 mm |
| Tin under the ledge above | 5.95 gap less 2.4 ledge | 3.55 mm |
| Tin rolling over the bump | 3 mm rise | 1.9 mm |
| Bow-tie key in its pocket | 12 x 8 key | 0.1 mm per side, deliberately snug |
| Top strap under the shelf | 334 in 337 | 3 mm |
| Tins under the rear top strap | 328.4 under 332 | 3.6 mm |
| Front tin over the front strap | 3.5 over 2 | 1.5 mm |
| Tin between walls | 110 in 114 | 2 mm per end |
| Tin rim on ledge | 10 mm ledge | 6 mm bearing with the tin pushed to one side |
| Strap tab in its pocket; tie between walls | 13 in 13.4; 113.6 in 114 | 0.2 mm per side |
| V ridge in its groove | 2.0 in 2.2 | 0.2 mm |
| M3 holes; nut pockets | 3.4; 5.7 across flats | 0.4; 0.2 mm |
| Panels on the bed | up to 228 x 182 on 250 | 22 mm |

None of these has been test-fitted.

**Loading.** Each level is independent, last in, first out. The front tin rests
behind a low bump (`stop_h`) and sticks out about 15 mm past the walls, so it is
rolled out over the bump by its nose. To load, rest a tin on the tab in front of
the bump and push the row back. The gap between that tab and the ledge must
stay open: the tin on the level below rises through it.

**Open walls and guide strip.** Each panel is a 5 mm perimeter frame with one
crossed pair of 4 mm braces and the rails running across it, all 7 mm thick and
flush on the inside face. A 4 mm guide strip runs the full depth of each level
at tin-axle height, the only place a skewed tin's rim touches, so a rim never
crosses a window edge. Ledges, bumps and back stops are extruded from the outer
face right through the wall; started from the inner face, they would print in
mid-air over a window.

**Joints.** Everything stays within the wall thickness:

- *Vertical seam (`split_y`):* M3 x 16 bolts along Y through the two abutting
  posts, heads and nuts in the frame openings. Ledges behind the seam sit
  `seam_drop` higher, so a tin rolling forward steps down, not up.
- *Horizontal seam (`split_z`, midway between a guide strip and the rail
  above):* bow-tie keys, because the rails leave no room to insert bolts. The
  pockets open only to the outer face; each key gets a drop of superglue, and
  the upper panels' weight keeps the seam closed. A 45-degree V ridge on the
  lower panels stops the halves slipping sideways.
- *Straps and ties:* the strap tabs sit in pockets in the outer face, with
  their nuts in the tabs; the ties screw in from outside with countersunk
  heads. Only the straps' 2 mm bands pass under and over the walls, because the
  tins fill the space between them.

**First print.** Print the two lower front panels and two straps, and try three
tins on each level. Check that tins roll at 2 degrees, that the bump holds a tin
that rolls forward one place, that the key pockets and strap pockets bridged
cleanly (about 9 and 13 mm), and that the front posts feel firm. Raise `stop_h`
to 4 if a tin escapes, or lower it to 2 if it is hard to roll out.

### climbing-frame/

1:20 printable scale model of the planned kids' garden climbing frame in
finished planed (PAR) timber: a 2611 x 2000 x 2300 mm post-and-rail cuboid of
94 mm posts, a 614 mm deck strip at 1500 mm joining a ladder to a slide, and
two 94 x 145 cross beams near the centre that carry a swing each and six
monkey-bar rungs at 300 mm pitch, a boarded climbing wall up to the deck on
the slide end and a rope net on the far end. Drawn in real millimetres and scaled at the end, like
`home-model/`.

| File | Role |
|------|------|
| `_climbing_frame.scad` | Shared library — all dimensions and modules; no top-level geometry |
| `climbing_frame.scad` | Renderable — posts, rails, cross beams, monkey bars, deck, ladder, knee braces, climbing wall and net bearer |
| `climbing_slide.scad` | Renderable — slide chute, exported chute-underside down |
| `climbing_swing.scad` | Renderable — seat, chain rods and hanger bar; print two |
| `climbing_net.scad` | Renderable — rope net lattice, exported flat; print once |
| `climbing_assembly.scad` | Viewing aid (`$fn = 32`), not a printable part |
| `climbing_frame_aframe.scad` | Renderable — the frame with `aframe_end = true`: raked legs and an apex tie at the X = 2611 end |
| `climbing_net_aframe.scad` | Renderable — trapezoid rope net for the A-frame end, exported flat; print once |
| `climbing_assembly_aframe.scad` | Viewing aid (`$fn = 32`) for the A-frame end, not a printable part |
| `climbing_*.parameters.json` | Customizer manifests: frame `scale_denominator`, `ladder_angle`, `frame_depth`, `post_size`, `corner_radius`, `beam_depth`, `rung_count`, `rung_pitch`, `knee_braces`, `climbing_wall`, `hold_count`, `end_net`, `bearer_z`; slide `scale_denominator`, `slide_run`; swing `scale_denominator`, `beam_depth`; net `scale_denominator`, `frame_depth`, `post_size`, `beam_depth`, `bearer_z`, `net_width`, `net_mesh`; assembly all of these plus `show_ground`. The `*_aframe` manifests copy the frame, net and assembly entries byte for byte, the net and assembly ones minus `net_width` |
| `cut-list.md` | Hand-written cut list: finished sections, cut and stock lengths, Belfast prices gathered 20 October 2026, beam-check appendix |
| `meta.json` | Description, assembly as hero, printing notes |

**Frame axes**: X along the 2.61 m edge, Y along the `frame_depth` edge, Z up.
Origin at ground level at the slide-end corner of the front edge (Y = 0). The
slide leaves Y = 0 towards -Y; the ladder leaves Y = `frame_depth` towards +Y.

**Printed-mm features**: rungs (ladder and monkey bars) 1.75 mm, chains
2.4 mm, seat 2 mm, slide bed 2 mm, slide cheeks 1.6 mm, hanger bar 3 mm and net rope 1.4 mm are
declared as printed mm times `scale_denominator`, so they survive a scale
change. Timber sections are real millimetres.

**Geometry notes**:
- Posts and all top rails and beams go through one `member()` helper, which
  extrudes an `offset`-rounded rectangle along the box's long axis so the
  long edges are eased by `corner_radius` (0 gives sharp edges). Stiles,
  braces, joists and boards are plain sharp-edged boxes.
- The front, rear and near side rails are `post_size` square (Z 2206–2300).
  The divider rail (X 614–708, sharing the divider posts' line, centreline
  661, derived from `slide_opening` = 520) and the far side rail are `beam_depth` on edge (Z 2155–2300), and
  carry the two cross beams along X from X = 614 to 2611 at
  `frame_depth x 0.35` and `x 0.65` (Y 700 and 1300 by default).
- Monkey-bar rungs span the clear gap between the beams at Z = 2250, from the
  named `monkey_rung_start = divider_x1 + 150 + rung_d / 2` (875.5) at `rung_pitch`. The defaults are six rungs
  at 300 mm (X 875.5–2375.5), whose 265 mm gaps clear the 89–230 mm rigid-opening
  head-entrapment band. A top-level `assert` stops the last rung passing the
  far side rail, and its message names `max_rungs` for the chosen pitch (6 at
  300, 5 at 350), since some manifest combinations such as 7 rungs at 350
  cannot fit. `scripts/test_climbing_frame.py` checks that `rung_count <=
  max_rungs` matches the assert at every corner of the manifest ranges.
- The deck is 27 x 120 boards along X with 5 mm gaps, top at Z = 1500, on
  three 45 x 95 joists along Y. The deck ends at the divider line (X = 614).
- The slide bay: `slide_opening` (520) is the clear X between the corner post
  and the divider post, sized for bought 3 m wave slides whose tops are
  480–506 mm wide. `slide_x0` and `ladder_x0` (104) centre the 500 mm chute
  and ladder in it, 10 mm clear each side. `swing_bay_clear` (1809) is the
  clear width from the divider rail to the far rail, so `frame_x` (2611) and
  the swing positions follow the opening.
- Knee braces (`knee_braces`) are 44 x 94 bars at 45 degrees in the Y–Z
  plane on the four corner posts. Each runs from Z = 1900 on the post to the
  side rail's underside and is clipped flush to both faces.
- Ladder stiles are 44 x 94 mm, centred on the deck's rear edge so each
  straddles the deck for a solid union, and cut flush with the deck top and
  the ground.
- The slide is a straight chute with no run-out, clipped to Y <= 0 and
  Z >= 0 so its top mates flat to the deck edge and its foot stands on the
  ground; it exports chute-underside-down for a support-free print.
- The swing's chain plane is tangent to the seat's rear edge, so the whole
  swing lies flat on its back for printing. Swing 1 hangs under the front
  cross beam at X = 1236 and swing 2 under the rear beam at X = 1911, 480 mm
  of seat clearance from the net on the X = 2611 face. The
  hanger bar's top sits at the beam underside (`frame_h - beam_depth`), and
  the bar is glued on the beam centreline. The beams have no pegs or holes.
- The climbing wall (`climbing_wall`) is 44 x 94 boards along Y on the
  outside of the X = 0 corner posts (X -44..0), the full `frame_depth` long.
  They stack from `wall_base_z = 100` at a 100 mm pitch (6 mm gaps) while the
  board top stays at or below the deck top: 14 boards, the top one flush at
  1494. A 44 x 94 mid stile stands behind them at Y = `frame_depth / 2`
  (X 0..44) from the ground to the deck boards' underside (Z 1473).
  `hold_count` (0–12) draws that many 80 x 60 x 40 mm holds with 10 mm eased
  corners on the board faces, at a fixed list of [Y, Z] positions whose Y
  scales with `frame_depth / 2000`. A hold whose 60 mm height would cross a
  board gap snaps to the nearest board centre.
- With `end_net`, a 94 x 94 `member()` bearer runs along Y between the
  inner faces of the X = 2611 posts at Z `bearer_z`..`bearer_z + post_size`
  (150–244). `climbing_net` is a lattice of `rope_d` round rods,
  `net_width` wide centred on the depth. Verticals sit every `net_mesh` from
  the near edge, plus a closing rope on the far edge when the pitch misses
  it. Horizontals sit every `net_mesh` from the bearer top up to below the
  far side rail underside (6 verticals and 7 horizontals by default). The
  verticals run from the bottom rope's underside to `corner_radius + eps`
  past the rail underside, and the assembly sets the net `eps` into the
  X = 2611 face, so the union overlaps the bearer and rail by volume.
  `net_print()` lies flat (local X = frame Y, local Y = frame Z) and
  `net_real()` stands it on the face with `rotate([90, 0, 90])`. A top-level
  `assert` limits `net_width` to `frame_depth - 2 * post_size`. The
  900–1800 range does not fit a 1500 mm deep frame.
- `show_ground` (assembly only) adds a 50 mm ground slab and the 700 mm
  concreted post stubs below Z = 0. The frame STL has no stubs and stands
  flat. There is no ground tile to mate, so no `mating_pairs`.

**A-frame end**: `aframe_end` is a top-level library switch, default
`false`. It is not a customizer parameter and is in no manifest. The three
`*_aframe` renderables set it to `true` after their `include`, because an
including file's assignment overrides the library's. With it true:
- The X = 2611 posts become two `post_size` legs. Each foot is centred on its
  ground corner and each top is centred under its cross beam at `beam_z0`.
  Each leg is a `member_z` rotated about X by the rake and clipped flat at
  Z 0 and `beam_z0`. The rake is
  `atan((beam_y[0] - post_size / 2) / beam_z0)`, so it follows the frame
  depth: 16.9 degrees at 2000, 12.5 at 1500 and 21 at 2500. The rear leg is
  the front one mirrored about `frame_depth / 2`. `leg_inner_y(z)` gives the
  front leg's raked inner face.
- A 94 x 94 apex tie runs between the legs' inner faces at
  Z `beam_z0 - post_size`..`beam_z0` (2061–2155) and replaces the far side
  rail. The front and rear top rails stop at the divider rail, and
  `braces()` draws only the X = 0 pair. The tie and the bearer span their
  gap at its widest point, their underside, so their ends bury into the
  legs. That makes the tie 559 long and the bearer 1717.
- `net_print()` draws a trapezoid. Rows are every `net_mesh` from the
  bearer top up to half a mesh below the tie underside, and the tie acts as
  the top rope. Columns are every `net_mesh` centred on `frame_depth / 2`.
  A column is kept only if it crosses at least two rows. Each row runs leg
  face to leg face. The lattice is the rectangular one intersected with the
  A's inside outline, plus two border rods along the leg faces so it prints
  as one piece. At defaults that gives 6 rows (Z 244–1744, 1660 down to 751
  long), 4 columns (Y 550–1450) and 22 crossings. `net_width` is ignored, and
  the `net_width` assert is skipped. `net_real()` centres the net on the leg
  plane X = `frame_x - post_size / 2`.
- In the assembly, `ground()` adds raked leg stubs clipped to
  Z −`post_bury`..`eps`.

**Parameter sharing**: set `scale_denominator` identically on every part, and
keep `slide_run`, `ladder_angle`, `frame_depth`, `post_size`, `beam_depth`,
`bearer_z`, `net_width` and `net_mesh` matching between frame, slide, swing,
net and assembly.

### component-storage-box/

A single-piece open-top organiser for electronics components that fills a
Bambu Lab A1 plate: 250 x 250 x 70 mm, a 5 x 5 grid of 50 mm cells tiled
into ten compartments. No lid or stacking features.

| File | Role |
|------|------|
| `_component_storage_box.scad` | Library — `$fn = 64`, named dimensions, the `compartments` list, layout asserts, modules `rrect()`, `cavity()`, `component_box()`; no top-level geometry |
| `component_box.scad` | Renderable — the box, centred on X/Y with its floor at z=0 |
| `component_box.parameters.json` | Customizer manifest — `plate_xy`, `outer_h`, `wall_outer`, `wall_inner`, `floor_t`, `corner_r`, `cavity_r` |
| `meta.json` | Project metadata (`complex_interior: true`, no hero) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

Layout (columns from the left, rows from the back; letters are compartments,
`s`/`t` are the two 1x1 cells):

```
A A A B B
C C C E s
D D D E t
p q H H H
p q H H H
```

(`compartments` entries are `[col, row, cols_wide, rows_deep]` with rows
counted from the front, -Y.) Render-time asserts require every cell in exactly
one compartment and no span of 4 or more cells.

Each cavity is its cell block inset by `wall_outer` on a perimeter edge and by
`wall_inner / 2` on an interior edge, so adjacent cavities leave a
`wall_inner` divider. The 50 mm figure is the grid pitch, not the clear
interior: a middle 1x1 cell is about 48.8 mm clear. Wall and floor defaults
are first guesses to refine from a test print.

### desk-armrest/

A clip-on elbow rest for a standing desk. One YZ profile is extruded along X
(the width): Y = 0 is the desk edge, the tabletop sits in -Y inside the mouth,
the arm reaches +Y, and the jaw underside is Z = 0. The source stays Z-up in its
mounted orientation; it prints on its side (see `printing_notes`).

| File | Role |
|------|------|
| `desk_armrest.scad` | Renderable — single file, no library split, no inter-file dependencies (no `dependency-graph.md`, same as `ukulele-wall-hook`) |
| `desk_armrest.parameters.json` | Customizer manifest — `desk_t`, `fit_clearance`, `reach`, `width`, `under_desk`, `over_desk`, `jaw_t`, `pad_t`, `arm_root_t`, `arm_tip_t` |
| `meta.json` | Project metadata (no hero) |

**Key parameters**: the mouth gap is `desk_t + fit_clearance` (19.37 + 0.3 =
19.67 mm); raise `fit_clearance` if a print is tight. Under elbow load the part
pivots on the desk's top edge and only the lower jaw's far end resists lift, so
`under_desk` (70) is longer than `over_desk` (40). `arm_root_t` to `arm_tip_t`
is the arm taper. Asserts guard the taper direction, the chamfer and corner
radius against thin sections, and `arm_root_t < z_top`; the manifest minimums
(`desk_t` 15, `jaw_t`/`pad_t` 6, `arm_root_t` 20) keep every customizer
combination passing them, and `scripts/test_desk_armrest.py` checks this.

### drawer-organiser/

Gridfinity-compatible drawer organiser sized for a 630×424×69mm drawer
(effective floor width; see `layout.md`'s note on the original 628mm
measurement). The floor is a 15×10 grid (630×420mm, 42mm cell pitch) tiled as
3 columns × 2 rows of 5×5 tiles, plus bins, a full-drawer assembly preview,
and a printable, bed-splittable STL for every container in that preview.
`complex_interior: true` (extra orthographic views) is set in `meta.json`. Full geometry derivation,
measured tolerances, print/glue order, and the print list live in
[`drawer-organiser/layout.md`](../drawer-organiser/layout.md) — this section
is a summary.

| File | Role |
|------|------|
| `_drawer_organiser.scad` | Shared library — all parameters (Gridfinity profile constants, seam geometry, drawer dimensions) and modules (`rrect`, `cell_grid`, `bin_base_pad`, `plate_socket`, `baseplate`, `bin`, `bin_part`, `container`, `container_shell`, `container_part`, `container_dividers`, `side_flare`); no top-level geometry |
| `drawer_baseplate_5x5.scad` / `drawer_baseplate_5x5_back.scad` | Renderable — 5×5 (210×210mm) baseplate tile; `_back` omits the +Y tabs so the rear row's outer edge stays flat against the drawer wall (×3 each for the 15×10 floor) |
| `drawer_baseplate_4x5.scad` / `drawer_baseplate_4x5_back.scad` | Renderable — 4×5 (168×210mm) tile; not part of the canonical 15×10 floor (superseded by the all-5×5 layout in issue #315) but kept as optional parts for narrower drawers |
| `drawer_bin_5x5.scad` | Renderable — 5×5×8-unit (210×210×56mm) storage bin, the largest that fits an A1's 250mm bed |
| `drawer_bin_10x5_half.scad` | Renderable — half of a 10×5 (420×210×56mm) bin, via `bin_part()`; each half is 209.75×209.5mm; the two halves are the *same part* (X/Y symmetric) — print two, rotate one 180° about Z, glue |
| `drawer_filler.scad` | Renderable — 19.5×210×4.65mm edge-filler strip (optional; the 15×10 grid has no width slack for a 630mm drawer, so this is for wider drawers via the customizer's `fill_w`) |
| `drawer_container_left.scad` | Renderable — whole 3×10-cell left container (126×420×69mm assembled), too long for the bed; ships pre-split as `drawer_container_left_front`/`_back` (customizer `split_parts`/`part_index` remain for other bed sizes) |
| `drawer_container_left_front.scad` / `drawer_container_left_back.scad` | Renderable — the left container's two printable pieces, split 5+5 cells along Y at the baseplate tile seam itself (144.25×209.75mm each); mirror images, not interchangeable, since the outer wall flares |
| `drawer_container_back_4x6.scad` | Renderable — whole unflared 4×6-cell back-row container (168×252×69mm assembled, 167.5×251.5mm actual, 1.5mm over the bed); this one file *is* both the back-left and back-centre container (neither flares); ships pre-split as `drawer_container_back_4x6_half` |
| `drawer_container_back_4x6_half.scad` | Renderable — one printable piece of the unflared back-row container, split 3+3 along Y offset from the baseplate tile seam (167.5×125.75mm); 180°-symmetric, so this one file is both halves — print four (two per container, one of each pair rotated 180° about Z) |
| `drawer_container_back_4x6_half_divided.scad` | Renderable — the same back-row half piece with five upright dividers across its width (six equal segments), 3/4 of the container height and half its interior depth, centred; identical footprint and baseplate fit to `_half` |
| `drawer_container_back_4x6_right.scad` | Renderable — whole 4×6-cell back-right container (flared on its outer/+X wall, 186.25mm at the rim); ships pre-split as `drawer_container_back_4x6_right_front`/`_back` |
| `drawer_container_back_4x6_right_front.scad` / `_back.scad` | Renderable — the back-right container's two printable pieces, split 3+3 along Y offset from the tile seam (186.25×125.75mm each); mirror images because the flare breaks the rotational symmetry that lets `_half` serve both sides |
| `drawer_container_front_5x4.scad` | Renderable — 5×4-cell unflared wide front container (210×168mm assembled, 209.5×167.5mm actual); fits the bed whole, so no piece files (issue #334 split the former 8×4 into this and a 3×4) |
| `drawer_container_front_3x4.scad` | Renderable — 3×4-cell unflared front container; fits the bed whole, so no piece files (issue #324's "3x3" — see `layout.md`); serves both front 3×4 positions (columns 9–11 and 12–14) — print two |
| `drawer_container_front_1x3.scad` | Renderable — 1×3-cell front container in the drawer's last column (flared on its outer/+X wall); fits the bed whole |
| `drawer_container_front_1x1.scad` | Renderable — single-cell container behind the 1×3 (flared on its outer/+X wall); fits the bed whole, and a 1-cell axis cannot split, so it calls `container()` directly with no `split_parts` |
| `drawer_assembly.scad` | Renderable — full-drawer preview: the whole 15×10 baseplate floor plus nine seated, coloured containers (four of which flare outward to follow the drawer's 630→670mm flare); the back-centre container's front half carries the five-plate divider bank of `drawer_container_back_4x6_half_divided`; a **viewing aid, not a printable part** — not tiled for the print bed; renders at `$fn = 32` like `nz-ski-fields/assembly.scad` |
| `<basename>.parameters.json` | In-browser customizer manifests for every renderable above |
| `meta.json` | Project metadata: `complex_interior`, `mating_pairs` (bin↔baseplate pairs), extensive `printing_notes` (seam assembly, split/glue instructions per part) |
| `dependency-graph.md` | Auto-generated `include` dependency graph — every renderable includes `_drawer_organiser.scad` |
| `layout.md` | Full design reference: grid arithmetic, Gridfinity profile constants, interlocking-seam derivation and history (issues #304/#305/#309/#310), edge fillers, container layout and flare math, bed-splitting tables, print list |

**Key parameters** (all in `_drawer_organiser.scad`): `cell_pitch = 42`
(Gridfinity pitch); Gridfinity profile constants for the bin base pad and
baseplate socket rings (four-ring hull stacks per cell, see "Beveled
Transitions" convention below); `plate_height = 4.65`, `height_unit = 7`;
seam constants `seam_tab_neck_w = 1.6`, `seam_tab_neck_len = 0.6`,
`seam_tab_head_w = 3.6`, `seam_tab_depth = 2.0`, `seam_tab_root`,
`seam_tab_fillet`, `seam_clearance = 0.4` (barbed-tab profile, see
[Cross-project patterns](#cross-project-patterns) above); drawer
constants `drawer_bottom_w = 630`, `drawer_top_w = 670`, `drawer_height = 69`,
`drawer_grid_x = 15`, `drawer_grid_y = 10`, `container_wall_clear = 1.5`.

**Bed-splitting**: see [Cross-project patterns](#cross-project-patterns)
above for the general pattern shared with `nz-ski-fields`. `bin_part()` splits a bin
along one axis at cell boundaries; `container_part()` does the same for the
assembly-preview containers. Four of the nine seated containers — left, the
back-left and back-centre 4×6s, and back-right — exceed a 250mm print bed and
ship pre-split (the 4×6 back containers miss by only 1.5mm at 251.5mm deep);
the 5×4, 3×4, 1×3 and 1×1 fit the bed whole and have no piece files.

`_drawer_organiser.scad` is also included across projects by
`long-drawer-organiser/_drawer_long.scad`; any change to it re-renders both
projects.

### esp32-display-case/

Two-part snap-fit enclosure for the ESP32-2432S028R 2.8" 240×320 resistive-touch
TFT board ("Cheap Yellow Display" / CYD), with an integrated snap-in holder for
the board's bundled touchscreen stylus. A rear shell clears the back-side
components (ESP32, USB, JST connectors) and carries two saddle clips for the
stylus on one exterior long wall; a front bezel with a display window snaps
over the shell's exterior via a skirt, sandwiching the board between them.
Both parts print upright, base-down, like `hex-connector` and `sink-tray`.

| File | Role |
|------|------|
| `_esp32_display_case.scad` | Shared library — all parameters and modules (`rbox`, `pen_clip`, `case_back`, `case_front`); no top-level geometry |
| `case_back.scad` | Renderable — rear shell with cavity, corner support posts, side-wall vents, and stylus clips |
| `case_front.scad` | Renderable — front bezel with display window and snap skirt |
| `case_back.parameters.json` | In-browser customizer manifest for `case_back` (board dims, wall, fit clearance, port margin, stylus holder toggle/dims) |
| `case_front.parameters.json` | In-browser customizer manifest for `case_front` (board dims, window size/offset, skirt clearance) |
| `meta.json` | Project metadata (description, tags: electronics/enclosure/esp32, difficulty: intermediate, hardware BOM) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Board dimensions are published CYD community specs, not calipered** —
flagged "VERIFY w/ calipers" in the source and exposed as customizer
parameters so a test print can confirm fit. The stylus dimensions (`pen_*`)
are measured from caliper photos (issue #268): shaft diameter 4.1mm, overall
length ~87.4mm — close enough to the PCB long edge (86.5mm) that the stylus
runs the case's full length with only minor overhang at each end.

**Stylus clip (`pen_clip`)**: a saddle clip whose axis runs along Y, with the
mouth facing +Z so the pen drops in from above (support-free print). The clip
wraps `pen_clip_grip` degrees (default 220, i.e. >180) around the shaft — the
mouth opening is narrower than the shaft's diameter, which is what retains it.
Two clips sit on the shell's `+X` exterior wall, spaced `pen_clip_span` (55mm)
apart; each sinks 0.8mm into the wall so it fuses with the shell during
rendering.

**Cavity and venting**: the interior cavity is cut from the top of the floor
(`wall` thick) up through `component_depth + pcb_thickness`. Four corner
support posts stand inside the cavity (added after the cut, flush with the
cavity walls). Each of the four exterior walls gets a through-cut vent/port
slot, retaining a thin `floor_rail` (1.2mm) at the bottom; the long (X) walls'
vent width is reduced to fit between the two stylus clip footprints when
`pen_holder` is enabled.

**Front bezel skirt**: a downward skirt (`skirt_depth`, `skirt_wall`) sized to
the shell's exterior plus `skirt_clearance` (0.3mm) slides over the rear
shell and snaps by friction fit — no separate latch geometry.

### ha-carlink-enclosure/

Two-part, fully printed under-dash enclosure for the ha-carlink carrier PCB
v0.1 (St-John-Software/electronics, `hardware/ha-carlink/`, and
[`docs/ha-carlink/PCB.md`](https://git.home.bstjohn.net/St-John-Software/electronics/src/branch/main/docs/ha-carlink/PCB.md)
"Mechanical and enclosure"), fitted near a car's OBD-II port. The tray holds the board on
four M3 insert standoffs, carries a 14500 LiFePO4 backup-cell trough, and
exposes the USB-C ports and the OBD-II pigtail; the lid clamps the board down
and holds the cell in place. Every board figure comes from electronics'
`docs/ha-carlink/PCB.md`; the board is not yet ordered, so several values are marked
VERIFY in the source rather than calipered.

| File | Role |
|------|------|
| `_ha_carlink_enclosure.scad` | Shared library — `$fn = 64`, all parameters, asserts and modules (`rbox`, `insert_hole`, `hole_positions`, `cavity`, `trough_ribs`, `shelf`, `carlink_enclosure_base`, `lid_frame`, `carlink_enclosure_lid`); no top-level geometry |
| `carlink_enclosure_base.scad` | Renderable — tray with standoffs, cell trough, USB-C window, OBD-II wire slot and strain-relief shelf; prints floor-down, no supports |
| `carlink_enclosure_lid.scad` | Renderable — plate with a locating lip, four clamp bosses and a cell retainer rib; modelled outer-face-down so it also prints flat, no supports |
| `carlink_enclosure_base.parameters.json` | Customizer manifest — `wall`, `floor_t`, `corner_r`, `standoff_h`, `insert_hole_d`, `cell_d`, `cell_l`, `usb_span`, `usb_z0`, `usb_h`, `obd_h`, `cable_d`, `shelf_l`, `tie_pairs` |
| `carlink_enclosure_lid.parameters.json` | Customizer manifest — `wall`, `floor_t`, `corner_r`, `standoff_h`, `cell_d`, `cell_l` (shared with the base), `lid_t`, `lip_d`, `lip_clear`, `boss_extra`, `cell_retainer`, `retainer_gap` |
| `meta.json` | Project metadata, hardware BOM and printing notes |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Layout frame**: model X/Y are centred on the PCB, looking down at the
component side with X right and Y up — the opposite of the board document's
top-left-origin, Y-down convention. `function bpos(p) = [p[0] - pcb_l/2,
pcb_w/2 - p[1]]` converts a board-doc coordinate straight into the model
frame, so every cut-out position in the source is written as `bpos([x, y])`
against the numbers in electronics' `docs/ha-carlink/PCB.md` rather than hand-converted.
The cell trough extends the cavity toward -Y beyond the board's edge, so the
outer box is centred on the trough-inclusive midpoint `cav_cy`, not on the
board itself.

**Clamp-boss fixing (no corner posts)**: each of the board's four M3 holes
gets a floor-mounted standoff (`standoff_d` 7 mm, exactly `2 * pcb_keepout_r`
so it fills but never exceeds the board's 3.5 mm keep-out) carrying a blind
M3 heat-set insert, and a matching boss hanging from the lid directly above
it. One M3 x 30 countersunk screw per corner passes through the lid, down the
22 mm boss, presses the board onto the standoff, and threads into the insert.
Four screws fix board and lid together in one motion. A traditional
corner-post lid screw (offset from the board) was rejected because the
board's mounting holes sit at its square corners — a post there would collide
with the board outline; landing the boss directly on the hole avoids that
without moving the fixing off-axis. `boss_extra` gives the boss up to 2 mm of
downward-only trim room within the M3 x 30's reach (see "Measured vs
assumed"); the assert stack (`insert_hole_d`, `insert_depth`, `screw_l`)
keeps the pocket and screw geometrically consistent whichever of `standoff_h`,
`floor_t` or `lid_t` a customizer run changes.

**Trough and lead notch**: the backup cell lies in a trough along the -Y wall,
axis along X and centred at board X 53 (`trough_bx`/`trough_cx`), sized
`cell_d + trough_gap` by `cell_l + trough_gap`. A `rib_t` divider rib separates
the trough from the board cavity and is notched `lead_notch_w` wide, starting
`lead_sill` above the board top, centred on J2 at board X 88.15
(`jst_bx`/`notch_cx`; an assert keeps it inside J2's courtyard `jst_court_bx`),
so the cell's lead runs from the trough's +X end, past the end stop (about
3.8 mm gap) and through the notch to the connector. Two end-stop ribs
across the trough keep the cell from sliding along its axis. On the lid, an
optional (`cell_retainer`) `rib_t` rib running the length of the trough
presses down to `retainer_gap` above the cell top, stopping it lifting out
under vibration.

**Strain-relief shelf**: the OBD-II pigtail exits through a wall slot sized to
`obd_by0`-`obd_by1` (the terminal's wire-entry span) and then across a
floor-level shelf standing proud of the -X wall. The shelf carries a shallow
half-round groove along X that keys the cable jacket, plus `tie_pairs` pairs
of through-slots straddling the groove at `cable_d`-derived spacing so a zip
tie can clamp the jacket to the shelf instead of to the strain being taken by
the terminal's own screws.

**USB-C window**: a `usb_span` x `usb_h` window through the +X wall, starting
`usb_z0` above the board top and centred on `usb_by` (converted through
`bpos()`), lets both DevKitC-1 USB-C ports be plugged and unplugged without
opening the enclosure. The window position and size come from the board
design rather than a measured DevKitC-1, so `usb_z0`/`usb_h` are flagged
VERIFY in the source and are also the first things to check against a
real board before a final print.

**Antenna keep-out assert**: the DevKitC-1's Wi-Fi antenna end must stay
plastic-only, so a `for (p = pcb_holes) assert(...)` checks every fixing
circle (`standoff_d` wide, centred on each mounting hole) against the
`antenna_bx`/`antenna_by` rectangle and fails the render if any standoff or
boss would put metal (an insert or a screw) over that area — a boundary
that previously appeared once and might again if `pcb_holes` or the antenna
box is ever adjusted.

**Measured vs assumed**: every dimension traces to electronics' `docs/ha-carlink/PCB.md`
for v0.1, but several are the board's *design* figures, not a calipered
board, and are marked VERIFY in the source: the USB-C window height and
position (`usb_z0`, `usb_h`) against the actual DevKitC-1 module; the
DevKitC-1's width against the 7 mm boss at (96, 4) — if the real module is
wider than its stated 28 mm outline, reduce `standoff_d` to 6.5 rather than
moving the boss; the wrapped 14500 cell size
(`cell_d`, `cell_l`); the OBD-II pigtail jacket diameter (`cable_d`); the
5.08 mm terminal's wire-entry height (`obd_h`); and the M3 x 30 screw length
(`screw_l`) once the board and connectors are in hand.

### rf433-bridge-enclosure/

Two-part, fully printed box for the assembled RF433 bridge carrier board
(St-John-Software/electronics, `hardware/rf433-bridge/`, `docs/rf433-bridge/PCB.md`):
a 62 x 60 x 1.6 mm carrier with a DOIT ESP32 DevKit v1 (30-pin, USB-C) and an
Ebyte E07-M1101D CC1101 module soldered on. Modelled on ha-carlink-enclosure without the cell trough.

| File | Role |
|------|------|
| `_rf433_bridge_enclosure.scad` | Shared library — `$fn = 64`, parameters, asserts and modules (`rbox`, `insert_hole`, `hole_positions`, `sma_slot`, `rf433_enclosure_base`, `lid_frame`, `rf433_enclosure_lid`); no top-level geometry |
| `rf433_enclosure_base.scad` | Renderable — tray with standoffs, USB window, SMA slot and floor fixing holes; prints floor-down |
| `rf433_enclosure_lid.scad` | Renderable — plain plate with lip and four clamp bosses; modelled outer-face-down |
| `rf433_enclosure_base.parameters.json` | Customizer manifest — `wall`, `floor_t`, `corner_r`, `standoff_h`, `above_pcb`, `insert_hole_d`, `usb_span`, `usb_z0`, `usb_h`, `sma_z`, `sma_slot_w`, `floor_fixings`, `fixing_d` |
| `rf433_enclosure_lid.parameters.json` | Customizer manifest — shared `wall`, `floor_t`, `corner_r`, `standoff_h`, `above_pcb`, plus `lid_t`, `lip_d`, `lip_clear`, `boss_extra` |
| `meta.json` | Project metadata, hardware BOM and printing notes |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Layout frame**: as ha-carlink-enclosure, model X/Y are centred on the PCB and
`bpos()` converts board-document coordinates (top-left origin, Y down). The cavity is
no longer centred on the board: `cav_bx`/`cav_by` start `pcb_clear` outside the top and
left edges and grow to the measured overhangs, the devkit's USB-C face (Y 68.3) plus
`usb_gap` on the -Y side and the CC1101 module end (X 67.9) plus `mod_clear` on the +X
side. `cav_c` is the cavity centre in the model frame; the shell, cavity and lid lip are
translated by it, while standoffs and bosses stay at the board holes. Asserts keep the
devkit and module at least 0.5 mm from every wall and from each standoff circle.

**Clamp-boss fixing**: M3 heat-set inserts in four floor standoffs under the board
holes, four lid bosses and M3 x 25 countersunk screws, so one set of screws holds
lid and board. `boss_extra` may only shorten the boss, and the `screw_l` assert keeps
the screw reaching 4 mm into the insert.

**SMA slot**: the jack overhangs the +X edge, so an open-topped U slot (`sma_slot_w`
wide, axis `sma_z` above the board) in the +X wall lets the board drop in from above;
the antenna nut tightens inside the slot and the hinged antenna swings vertical
outside. A straight antenna needs a right-angle adapter.

**USB window**: `usb_span` x `usb_h` through the -Y wall at board X 22.7 (`usb_bx`).
The 0.1.0 test print confirmed its position; the wall moved out to the overhang.

**Floor fixings**: with `floor_fixings`, two countersunk holes through the floor at
board (48, 20) and (48, 56) let the empty tray be screwed to a wall or shelf before
the board is fitted. Asserts keep each head circle clear of the antenna keep-out,
devkit, module, floor edge and standoffs.

**Antenna keep-out**: the lid is a plain plate about 9 mm above the WROOM antenna end,
and an assert fails the render if any standoff, insert or screw sits in
`antenna_bx`/`antenna_by`. Customizer ranges are tied to the asserts by
`scripts/test_rf433_bridge_enclosure.py`.

**Measured vs assumed**: the devkit and module overhangs, `usb_bx` and the SMA axis
were caliper-measured on the assembled board on 2026-11-05 (electronics
`docs/rf433-bridge/PCB.md`). VERIFY in the source marks `sma_slot_w`, `screw_l` and
`mod_top`; the devkit X extent and height (`devkit_top`, 7.3 mm) are design values.

### heating-controller-box/

Two-part, fully printed wall enclosure for the ESP32-2432S028R (CYD) heating
and hot-water controller that replaces a Danfoss FP720 programmer. The build
itself (schematic, parts, wiring order) is documented in
[`docs/heating-controller/BUILD.md`](https://git.home.bstjohn.net/St-John-Software/electronics/src/branch/main/docs/heating-controller/BUILD.md)
in St-John-Software/electronics, outside this repository. The faceplate lid
frames the display and carries the two Hand-Off-Auto toggles, the two 230 V
indicator lamps and the carrier PCB, so the whole assembly is wired on the
bench; the base is a plain shell that screws to the wall in place of the FP720
and takes the two incoming cables.

| File | Role |
|------|------|
| `_heating_controller_box.scad` | Shared library — all parameters, asserts and modules (`rbox`, `insert_hole`, `flat_teardrop`, `toggle_cutout`, `carrier_positions`, `tie_anchor`, `stylus_sleeve`, `heating_controller_base`, `lid_frame`, `heating_controller_lid`); no top-level geometry |
| `heating_controller_base.scad` | Renderable — plain wall shell with corner posts, wall screws, bottom-wall cable slot, optional floor knockout, two cable-tie anchors, vents and stylus sleeve |
| `heating_controller_lid.scad` | Renderable — faceplate with framed display window, CYD bosses, four carrier insert posts and their rib frame, keyed toggle holes (key tab at the bottom), lamp holes, locating lip and countersunk lid screws |
| `heating_controller_base.parameters.json` | Customizer manifest for the base (cavity size and depth, inserts, cable slot position, width and height, floor knockout, tie anchors and tie width, vents, stylus sleeve) |
| `heating_controller_lid.parameters.json` | Customizer manifest for the lid (cavity size, inserts, window size/offset, CYD glass height, Y offset and gap to the carrier, toggle/lamp cut-outs, lamp body and positions, lid thickness) |
| `meta.json` | Project metadata, hardware BOM and printing notes |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Layout frame and board placement**: every position is in front-view
coordinates — X right and Y up as seen from the room, origin at the box
centre. The base floor (z=0) is the face against the wall and uses those
coordinates directly. The lid is modelled with its outer face at z=0 and
printed face-down as `mirror([1,0,0]) lid_frame()`, which keeps +Y as the top
of the fitted faceplate. The cavity is 158 x 132 x 72 mm. The 97 x 100 mm
carrier PCB hangs from four faceplate posts in the cavity's left part,
component side toward the wall, so the room sees it mirrored: layout
`x = board_right − board x`, with board-frame figures (x right, y down from
the board's top-left corner) matching the carrier's `generate.py`. The board
spans X −69..28 and Y −44..56, with `board_clear_left` (10 mm) to the left
wall and `board_clear_top` (10 mm) above it as the SELV-lead strips, and
`board_clear_bottom` (22 mm) of wiring channel between its bottom-edge
terminal row and the bottom wall. Its posts sit at X −65 and 24, Y 52 and −40.
J3 is at the board's right edge, its CPC entries facing a 12.5 mm gap to the
toggle bodies (`cpc_entry_clear` 12). The CYD sits on its lid bosses between
the board's solder side and the faceplate, centred at (−20.5, 20)
(`cyd_dy` 14 above the board centre) and between the carrier posts in Y. The
display window is centred 2.5 mm right (+X) of the CYD hole centre
(`window_off_x`), because the glass is not centred on the holes, per the
2026-11-05 bench fit. The toggles and lamps hang from the lid in a column right of the board, never
over it, with their rows at Y 37 and 3 (the CYD's Y centre ± `row_dy` 17).
Segregation is on the DRC-checked carrier, so there is no partition rib.
Depth, from the faceplate's outer face: lid 3 + posts 15.3 (0.3 glass gap +
9 CYD + `cyd_board_clear` 6) + board 1.6 + relay module stack 24.78 (8 mm
standoffs + 16.78) = 44.7 mm, against the base floor at 75 mm (3 + 72),
leaving about 30 mm; an assert holds it at `stack_floor_clear` (5 mm) or more.
The governing figure is the 70 mm as-built wiring depth plus `wiring_clear`
(5 mm), held by an assert on `lid_t + inner_d`. `vent_z1` is derived from
`inner_d` (slots span 5 to 66 mm above the floor). A
2.4 x 4 mm rib frame along the board outline ties the post feet together and
stiffens the 3 mm faceplate.

**Base**: a plain shell. A 24 x 12 mm slot through the bottom (-Y) wall at
X −18, flush with the floor and midway under J1 and J2, takes the two incoming
cables running up the wall surface. Two 10 x 10 x 6 mm cable-tie anchors at
X −24.5 and −11.5, Y −50, sit one under each cable: a 4.8 mm tie runs along X
through a slot under a bar the cable lies along. They are strain relief, not
a gland. An optional 24 x 8 mm floor knockout at Y −60.5 (`cable_floor`, off
by default) serves cables emerging from behind the box. The wall screws stay outside the board's projection: one in the
top SELV-lead gap, two in the wiring channel at X −58 and 55 and one in the
right column. The vents in the top and bottom walls follow U1's mirrored
position (X −62..−36). The lid locates with a lip, notched round the corner
posts, and screws down — no snap fit on a mains box.

**Fixings**: every screw goes into an M3 heat-set insert (12 in total), cut by
the single `insert_hole(depth)` module: a `insert_hole_d` (4.0) pocket at
least 6 mm deep with a 0.5 mm entry chamfer, in a boss or post at least 7 mm
across. Setting `insert_hole_d` to 2.6 turns every pocket into a self-tapping
pilot. The carrier screws (M3 x 6 from the component side, nylon preferred)
go into four 15.3 mm printed posts on the lid (Ø10 foot tapering to Ø8 tip)
on its H1–H4 89 x 92 mm pattern, which replace the base-mounted carrier
bosses; the board keeps 6 mm between its holes and mains copper, so steel
screws are acceptable. Nothing is earthed and no metal touches the
faceplate. The four corner posts are 8 mm across (a 7 mm post leaves only
about 1 mm of wall round the chamfered mouth) and their pockets are
`post_insert_depth` (8 mm) deep, so an M3 x 10 countersunk lid screw through
the 3 mm lid does not bottom out. The four 7.5 mm CYD bosses on the lid
underside set the glass `cyd_boss_gap` behind the lid; their pocket depth is
clamped to leave `lid_skin` (1.2 mm) on the display face.

**Unit test**: `scripts/test_heating_controller_box.py` evaluates the
library's top-level assignments and asserts in Python, at every
three-parameter corner of both manifests' ranges. Keep assignments and
asserts to arithmetic, `min`, `max`, comparisons and boolean operators (no
`norm` or user functions), or the parser cannot evaluate them; check
distances as squared sums instead.

**Toggle cut-out**: a 12 mm circle with a 1 mm-deep key tab of lid material
at 6 o'clock (bottom, -Y in the layout frame), so the switch travel is
vertical. `toggle_key_depth = 0` removes the tab.

**Stylus sleeve**: a solid 12.4 mm block on the outside of the +X wall,
standing on the wall face, with its bores running along Y. The 5.6 mm shaft
bore runs the full length and is open at the bottom so a stuck stylus can be
pushed out; an 8.4 mm counterbore 8 mm deep takes the 12 mm cap and leaves
4 mm of it proud to grip. Both bores use a flat-topped teardrop so they print
without supports. The sleeve is added after the base's cuts, so the +X wall
stays solid and the sleeve never opens into the cavity. It widens the base
to about 180 mm.

**Measured vs assumed**: measured (calipered 23 September 2026 and later
issue comments) — the CYD hole pitch, the toggle body, hole and key depth,
and the stylus, and the 70 mm as-built wiring depth from the faceplate front
(bench, 3 November 2026). From the carrier's `generate.py` and PCB.md — the board
outline (97 x 100 x 1.6), the H1–H4 89 x 92 mm pattern, the relay module
outline and position, U1's outline, the 8 mm module standoffs, the 16.78 mm
module height and U1's 20 mm. Assumed and exposed or marked VERIFY — the
CYD's 9 mm absolute thickness, `cyd_display_h` and
whether the glass is centred on the holes (`window_off_x`/`window_off_y`),
the CYD PCB outline, the toggle key width, the legend-plate, lamp-bezel and
lamp-body (`lamp_body_d`) footprints (clearance asserts only), the lamp hole
and the stylus bore clearances. The CYD's P1/CN1 connector positions are not
recorded; if they sit low on the module, its leads run outside the board
outline in the left strip, never across the mains band. The populated board
is dry-fitted on the printed faceplate, closed onto the box, before wiring.

### hex-connector/

A single-piece hexagonal connector: female socket at the bottom (10mm deep) and
male protrusion at the top (10mm). 7mm across-flats, 2mm walls (outer hex = 11mm
af), 30mm total height (20mm body + 10mm protrusion). 0.3mm diametral clearance
is baked into the socket so the protrusion fits with a loose press fit. A
`tip_bevel` (0.8mm taper) on the protrusion tip guides insertion. Print
protrusion-up; no supports needed.

| File | Role |
|------|------|
| `_hex_connector.scad` | Library — parameters and `hex_connector()` module (no top-level geometry) |
| `hex_connector.scad` | Renderable — includes library, calls `hex_connector()` |
| `hex_connector.parameters.json` | In-browser customizer manifest for `hex_connector` |
| `meta.json` | Project metadata (description, tags, version, difficulty) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Hex geometry**: `hex_prism(r, h)` sets `$fn = 6` directly on the `cylinder()`
call and applies `rotate([0, 0, 30])` to orient flat faces at top and bottom
(standard hex orientation). All hex geometry shares this primitive.

### home-model/

1:100 printable massing model of the owner's house, plot and garden room,
measured from the architect's 1:50 drawings (the PDF is not committed).
Solid volumes, roofs, chimney, bay, canopy and 0.5 mm window/door recesses
only; no internal walls.

| File | Role |
|------|------|
| `_home_model.scad` | Shared library — print-size features, derived expressions and modules; no top-level geometry |
| `_house_dimensions.scad` | Generated — verbatim copy of the house repository's `exports/3d-models/_house_dimensions.scad`; never edit |
| `home_house.scad` | Renderable — house with roofs, bay, canopy and chimney |
| `home_garden_room.scad` | Renderable — L-shaped shower/office/workshop with covered area on posts |
| `home_site_front.scad` / `home_site_rear.scad` | Renderables — plot tiles split at Y = 15000 so each fits a 250 mm bed; patio, path, driveway, fences and building recesses |
| `home_assembly.scad` | Viewing aid (`$fn = 32`), not a printable part and not a `meta.json` composite because the parts are not co-registered with the tiles |
| `home_*.parameters.json` | Customizer manifests: `scale_denominator` only |

**Site frame**: real mm for every part — X east (party wall side), Y towards
the rear garden, Z up; X = 0 at the west face of the rear extension, Y = 0 at
the main house front face. `scale_denominator` (default 100) divides
everything at the end, so set it identically on all four parts.

**Printed-mm features**: tile thickness 3 mm, relief 0.5 mm, fences 1.2 mm,
recesses 0.5 mm, seat recess 0.6 mm and fit clearance 0.2 mm are declared as
printed mm times `scale_denominator`, so they survive a scale change.

**Roofs**: the main gable is a prism extruded along X; the rear block roof is
a `hull()` hip prism that starts under the main ridge so the union forms the
valleys. Covered-area posts are approximate.

**Dimensions source**: every structural figure (plot, house, extensions,
garden room) and the opening and rooflight lists (`house_cuts_*`,
`garden_cuts_*`, `rooflights`, each `[plane, a0, a1, z0, z1]` or
`[x0, x1, y0, y1]`) come from `_house_dimensions.scad`, generated by the
private `St-John-Software/house` repository from its `house.yaml`. To
change a dimension, change `house.yaml` there, then copy the new
`exports/3d-models/_house_dimensions.scad` from that repository's `main` into
`home-model/` byte-for-byte. Its first line carries a body sha256, which
`scripts/test_home_model_dimensions.py` checks along with that
`_home_model.scad` reassigns none of the exported names; the house repository's
scheduled consumer check flags a copy that lags `main`. `_home_model.scad`
keeps only print-size features, `tile_split_y` and derived expressions such
as `main_ridge_y`.

### jigsaw-peg/

Replacement for a missing peg in a jigsaw item (issue #clw_01M48661F3RYQVAFSZ25KKYS7V).
Caliper readings from the photos: hole 3.78mm inside jaws, 6mm deep
(reporter); existing peg 5.81mm across, standing 7.16-7.66mm above the piece.

| File | Role |
|------|------|
| `jigsaw_peg.scad` | Renderable — single self-contained file, no library split, no inter-file dependencies (same pattern as `bench-dog-blank/`) |
| `jigsaw_peg.parameters.json` | In-browser customizer manifest (`hole_d`, `hole_depth`, `seat_gap`, `head_d`, `head_h`, `head_chamfer`, `clearance`) |
| `meta.json` | Project metadata (description, tags: replacement/toy-parts, difficulty: beginner, `printing_notes`) |

**Fit and seating**: `shank_d = hole_d - clearance` (3.6mm; 0.2mm diametral
suits a 0.4mm nozzle, which prints small cylinders slightly oversize) gives a
slip fit to glue in. `shank_len = hole_depth - seat_gap` (5.5mm) keeps the
shank shorter than the hole so the head lands on the piece first; an
`assert(seat_gap >= 0)` guards this. `head_h` defaults to 7.4mm, splitting the
two height readings.

**Orientation**: Z-up with the head's top face on the bed and the shank
rising from it, so it prints without supports. The 0.5mm 45° chamfer stands
in for the original's softened edge; it prints cleanly head-down where a
fillet would not.

### long-drawer-organiser/

Gridfinity-compatible organiser for a second, 422×425×69mm long-implement
drawer (spatulas, whisks, a stick blender). A 10×10 floor (420×420mm) of the
drawer-organiser's own `drawer_baseplate_5x5` and `_back` tiles, two of each.
A straight flared 2×10 (columns 1–2) and unflared 4×10 (columns 3–6) fill
columns 1–6. Two 2×8 slots (each the already printed 2×5 half plus a 2×3 back
piece), a three-sided 4×1 across their front and a 4×1 open towards the drawer's right wall
behind them fill columns 7–10. It is its own gallery project but shares the geometry
library by cross-project include rather than a copy:
`include <../drawer-organiser/_drawer_organiser.scad>`. `complex_interior: true`
and `hero: drawer_long_assembly.stl` are set in `meta.json`. Measurements,
clear widths and the print list live in
[`long-drawer-organiser/layout.md`](../long-drawer-organiser/layout.md).

| File | Role |
|------|------|
| `_drawer_long.scad` | Library — the long drawer's named dimensions (422mm floor width, measured by fitting two 5 × 5 tiles after widening the drawer with an adjustable knife holder; 425mm depth; 10×10 grid) and `long_left_flare()` and `long_left_cols`, with an `assert` that it equals `side_flare()`; includes `../drawer-organiser/_drawer_organiser.scad`; no top-level geometry |
| `drawer_long_container_left_2x10.scad` | Renderable — whole flared 2×10 container, columns 1–2 (viewing aid) |
| `drawer_long_container_left_2x10_front.scad` / `_left_2x10_back.scad` | Renderable — printable five-cell halves of the flared 2×10 (83.5×209.75mm; mirror images because of the flare); print one each |
| `drawer_long_container_centre_4x10.scad` | Renderable — whole unflared 4×10 container, columns 3–6 (viewing aid) |
| `drawer_long_container_centre_4x10_half.scad` | Renderable — printable five-cell half of the unflared 4×10 (167.5×209.75mm); both halves are this part, print two |
| `drawer_long_container_2x8.scad` | Renderable — whole 2×8-cell narrow slot (columns 7–8 and 9–10); keeps the split customizer |
| `drawer_long_container_2x10_half.scad` | Renderable — the already printed 2×5 half (83.5×209.75mm), the front five cells of a 2×8 slot; print two |
| `drawer_long_container_2x8_back.scad` | Renderable — the 2×3 back piece (83.5×125.75mm) of a 2×8 slot; print two |
| `drawer_long_container_4x1.scad` | Renderable — three-sided 4×1 across the front of columns 7–10 (floor 167.5×41.5mm with full base pads; keeps the +Y long and +X short walls; seats rotated 180°, open towards the slots and the right wall); print one |
| `drawer_long_container_4x1_rear.scad` | Renderable — 4×1 behind the narrow slots (row 10), seats rotated 180° with its open short side at +X (the drawer's right wall; `open_right` flips which side of the part is open); keeps both long walls and the +X short wall; print one |
| `drawer_long_assembly.scad` | Renderable — viewing-aid preview: 10×10 floor, straight 2×10 + 4×10 wide pair, two 2×8 slots, the three-sided front 4×1 and the rear 4×1, both seated rotated 180° with open short sides at +X |
| `<basename>.parameters.json` | In-browser customizer manifests for every renderable except the assembly |
| `meta.json` | Project metadata: `hero`, `complex_interior`, `relatedModels: ["drawer-organiser"]`, `mating_pairs` (half piece ↔ drawer-organiser baseplate; cross-project STLs resolve from flat `site/`), `printing_notes` |
| `dependency-graph.md` | Auto-generated `include` graph; the shared library appears as an external `../drawer-organiser/_drawer_organiser.scad` node |
| `layout.md` | Measurements and their sources, grid, flare, column table with clear widths, seams, mating checks, print list |

**Key parameters**: `long_drawer_grid_x = 10`, `long_drawer_slack = 2`,
`long_drawer_floor_w = 422`, `long_drawer_depth = 425`, `long_left_flare()`,
`long_open_container()` (container with chosen walls dropped above the floor slab)
(all in `_drawer_long.scad`); the shared Gridfinity constants come from
`_drawer_organiser.scad`.

### macbook-pro-laptop-stand/

Vertical laptop dock: two swept arch ribbons joined at end-feet, with a central
slot the closed laptop slides into edge-down. Slot floor is flat (XY face) so
the laptop's bottom edge seats level between two vertical side walls. Symmetric /
upright model; prints base-down without supports. Ships in
two variants: the original single-slot stand and a dual-slot stand that holds
two laptops side by side.

| File | Role |
|------|------|
| `laptop_stand.scad` | Renderable — parametric arch stand; profiles sampled from an existing mesh and scaled by `sx`/`sy`/`sz` factors |
| `laptop_stand.parameters.json` | Parameter manifest — exposes `slot_gap` (5–40 mm, default 18), `groove_depth`, `stand_width`, `stand_depth`, `stand_height` |
| `dual_laptop_stand.scad` | Renderable — dual-slot variant; same arch profiles, two parallel channels at ±`slot_spacing`/2 in Y |
| `dual_laptop_stand.parameters.json` | Parameter manifest — exposes `slot_gap_1` (default 18), `slot_gap_2` (default 16), `slot_spacing` (default 40), `groove_depth`, `stand_width` (240), `stand_depth` (180), `stand_height` |
| `meta.json` | Project metadata (description, tags, difficulty: intermediate, version 1.1.1, `printing_notes`: adaptive layer height over the near-horizontal arch crown, seam placement) |

**Key parameters**: `slot_gap = 18 mm` (laptop thickness + clearance); `slot_length` is always
wider than the arch so no un-slotted band remains at the shoulders. The arch profiles
(`outer_half`, `inner_half`) are sampled coordinates scaled by `sx/sy/sz` from the
reference size (240 × 150 × 100 mm). The dual variant uses `stand_depth = 180 mm`
(vs 150) so both slots fit within the depth-tapered crown with a ~23 mm divider wall.

### magnetic-tile-tray/

Open-top storage tray for a set of magnetic building tiles, printed in one
piece on a 256 mm bed: 245.91 mm square and 152.14 mm tall. The walls are built
in units of one square tile (two units high at the back, one at the front; the
side walls are one unit high over the front row and two behind it) and every
unit is a window opening for one loose insert: 6 back, 10 side and 3 front, 19
in all.

| File | Role |
|------|------|
| `_magnetic_tile_tray.scad` | Shared library — tile measurements, fits, shell, windows, wells, all three parts (no top-level geometry) |
| `magnetic_tile_tray.scad` | Renderable and hero — the tray |
| `magnetic_tile_window_test.scad` | Renderable — one wall unit on a foot, for tuning the insert fit before printing the tray |
| `magnetic_tile_well_test.scad` | Renderable — thin floorless slice of the tray, for trying every tile in its well before printing the tray |
| `magnetic_tile_tray.parameters.json`, `magnetic_tile_window_test.parameters.json`, `magnetic_tile_well_test.parameters.json` | In-browser customizer manifests |
| `meta.json` | Project metadata, including the test-pieces-first printing notes |
| `dependency-graph.md` | Auto-generated `include` graph |

**Layout.** The origin is the interior front-left corner; cell (col, row)
starts at `[col*pitch, row*pitch]`, row 0 at the low front wall.

| | Left | Centre | Right |
|---|---|---|---|
| Back | square | square | square |
| Middle | right isosceles | equilateral (both stacks) | rectangle |
| Front | square | tall triangle | (tall triangle) |

Dividers and ribs are 2.4 mm thick. The walls around the three back-row wells
(the two dividers between them and the full-width one along their front) are
`back_units` high, 149.74 mm above the floor and flush with the back wall; every
other divider and rib is one unit high, and taller stacks there rely on their
magnets. Each square well has a 22 mm finger slot through a divider onto a
neighbour's free pocket; the three through the back row's front divider run
from the floor to its top. The other wells are reached through their own free
space.

| Fit | Nominal | Clearance |
|---|---|---|
| Square tile in well | 74.87 in 76.37 | 0.75 mm per side; checked with the well test |
| Rectangle in well | 37.33 × 74.87 in 38.83 × 76.37 | 0.75 mm per side; checked with the well test |
| Equilateral, right isosceles | 74.87 mm edges | 0.75 mm off each edge, corners open; checked with the well test |
| Tall triangle | 145.0 in a 155.14 run | 0.75 mm off each edge, 8.6 mm spare lengthwise; checked with the well test |
| Insert in window | 49.82 in 49.97 | 0.15 mm total, sides and top: friction fit, tuned with the window test piece |
| Tray on bed | 245.91 on 250 | 4.09 mm |

**Side-wall step.** Over the front row the side walls are level with the front
wall (77.27 mm from the bed), so the tray has no high exposed corner at its very
front, where a child's knock would load it most. The step is at `step_y`, the
middle of the first left-to-right divider (77.57 mm from the interior front
face) and midway between the two side windows, leaving 14.4 mm of wall to each;
no partial window is cut. The exposed top front corner of the taller part is
rounded by `step_r` (20 mm), which leaves about 10.6 mm of wall to the nearest
window corner; an assert requires at least 8 mm. `step_fillet_r` (5 mm, 0 turns
it off) fillets the inside corner to reduce the stress there. Both radii are
library parameters, not customizer ones. With `back_units = 1` there is no step,
rounding or fillet, and 12 windows. The strength is not load-tested: above one
unit, the front edge of each tall part has no cross wall until the back row.

**Window shape.** A plain square of `insert_w + window_fit` (49.97 mm) with four
sharp corners. Its top is a flat bridge of about 50 mm, printed without
supports. The two upright sides grip the insert and it rests on the sill, so
the gap above it is only `window_fit` and a sagging bridge can touch its top
edge; check the sag on the window test piece. There are deliberately no
retaining nubs.

**Well test print.** `magnetic_tile_well_test()` intersects the tray itself with
a `well_test_h` (5 mm) slab just above the floor, so its wells cannot drift from
the real ones. It keeps the outer walls, dividers, ribs and finger slots, has no
floor or windows, and is one connected body; CI's mesh validation does not count
bodies, so recount them after changing a rib, divider or slot. It covers the
same bed area as the tray. It checks well outlines only, not finger access or
how a tall stack sits, and first-layer flare can narrow its bottom edge, which
the tray's wells do not have. Its manifest repeats the tray's `well_clear`,
`wall_t`, `tile_tall_h` and `tile_tall_apex` entries exactly; a value changed
there must also be set on the tray.

**Tall triangle.** Its shape is a photo estimate, not a measurement:
`tile_tall_h` is the base-to-apex length (145 mm) and `tile_tall_apex` places
the apex across the base (0.5 isosceles, 0 right triangle). If the tile turns
out to be a right triangle, set `tile_tall_apex = 0` and `tile_tall_h` to about
149.7; the front-left finger slot moves to the free side when the apex passes
0.5.

**Boolean order.** Shell, dividers and ribs are joined first and windows and
finger slots cut last, so a rib end buried in a wall never blocks a window.

### muesli-dispenser/

Rotary drum dispenser that bolts through the side wall of a ~200 x 300 x 200 mm
clip-lid cereal box: turning an external knob rotates a drum whose scoop
pocket carries muesli up from the box interior and out a chute below, no
reaching inside required. First food-contact model in the repo.

| File | Role |
|------|------|
| `_muesli_dispenser.scad` | Shared library — `$fn = 64`, all parameters, modules `dispenser_body()`, `dispenser_drum()`, `dispenser_cap()`, `dispenser_knob()`, `dispenser_ring()`, `dispenser_template()`, `dispenser_assembly()`; no top-level geometry |
| `dispenser_body.scad` | Renderable — housing: mounting flange, chamber around the drum, throat up to the wall port, chute down to the mouth |
| `dispenser_drum.scad` | Renderable — the rotating drum with its scoop pocket, end journals and hex drive shaft |
| `dispenser_cap.scad` | Renderable — end cap that closes the body's open end and journals the drum's far end |
| `dispenser_knob.scad` | Renderable — fluted external knob that presses onto the drum's hex shaft |
| `dispenser_ring.scad` | Renderable — internal reinforcing ring with captive M4 nut pockets, seats against the box's inside wall face opposite the flange |
| `dispenser_template.scad` | Renderable — flat drill guide for marking the wall port and four screw holes before cutting the box |
| `dispenser_assembly.scad` | Renderable — thumbnail-only preview of all parts assembled in place |
| `dispenser_drum.parameters.json` | Parameter manifest — exposes `pocket_depth` (12–40 mm, default 32) and `pocket_len` (20–56 mm, default 52) to tune dose without changing the drum's outer fit |
| `meta.json` | Project metadata — tags include `food-contact`; `hardware` lists the M4 screw/nut BOM; `printing_notes` cover material and assembly order |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Coordinate frame** (documented at the top of `_muesli_dispenser.scad`,
native OpenSCAD Z-up): the box's outer wall face is the plane Y = 0 with the
box interior at Y < 0; the drum axis runs horizontally along X at
`(Y = bore_y, Z = 0)`, parallel to the wall, with the knob on the +X end.
Muesli path: box interior → port through the wall at `Z = port_z` → funnel
throat sloping down and out → drum bore → half turn → chute → bowl.

**External-mechanism constraint (issues #512/#514)**: an earlier attempt at
this same dispenser was closed without merging because its crank and chute
ended up on opposite faces, putting the turning mechanism inside the box:
"Seems the cog to turn is on the inside of the box. The chute & user's handle
should both be on the outside, no?" (#514). The rebuilt design in this
directory routes both the knob (+X, past the box's side wall) and the chute
mouth (+Y, out over the bowl) to the exterior — see the coordinate-frame
comment above. Any future crank/rotary-mechanism model in this repo must put
every part the user actually touches or uses — the turning handle and the
output chute/spout — on the exterior of the enclosure, reachable without
opening it; this is the generalizable form of the constraint, not just a fact
about this one model.

**Food-contact material note**: `meta.json`'s `printing_notes` calls for
printing the food-contact parts (`dispenser_body`, `dispenser_drum`,
`dispenser_cap`, `dispenser_knob`, `dispenser_ring`) in a natural/uncoloured
food-contact-grade PETG with a stainless or hardened-steel nozzle (not
brass), avoiding PLA (softens under warm rinsing) and ABS/ASA
(styrene-based); hand-wash and air-dry, never dishwasher, since layer lines
trap crumbs. Follow the same material guidance for any future model tagged
`food-contact`.

### nz-ski-fields/

Topographic 3D terrain model of the Wakatipu and Cardrona Valley region (South
Island, NZ): a 35 km x 35 km bbox centred on (-44.97, 168.80) covering Fernhill,
Coronet Peak, Coronet Peak Flight Park, The Remarkables, and the former
Snow Park NZ site (Pisa Range). 100 mm model, 2.0x vertical exaggeration,
3 mm flat base. Ships as **three separately-printable parts** (lake / terrain /
snow) that share the same footprint and stack back into the full model.

| File | Role |
|------|------|
| `_ski_fields.scad` | Shared library — all parameters and geometry modules; no top-level geometry |
| `lake.scad` | Renderable — Lake Wakatipu insert, fills lake footprint from model bottom to water surface |
| `terrain.scad` | Renderable — lower terrain from base to snow line |
| `snow.scad` | Renderable — snow caps above `snow_line_m` |
| `assembly.scad` | Renderable — thumbnail-only preview stacking all three parts in colour (blue lake / grey terrain / white snow) via `color()`; renders from a 128px heightmap downsample so the exported STL stays small. Viewers no longer load `assembly.stl` — they instead render `lake.stl`/`terrain.stl`/`snow.stl` together as a coloured composite, per `meta.json`'s `assembly` field (see [web-viewer.md](web-viewer.md#composite-multi-colour-assembly-previews)) |
| `heightmap.png` | Committed binary asset — 512×512 8-bit grayscale heightmap (0..255 → `elev_min..elev_max` metres from `heightmap.json`) |
| `lake_bed.png` | Committed binary asset — 128×128 8-bit grayscale bathymetry map (grey 255 = bed at water surface / shore; grey 0 = full depth at model bottom) baked by `scripts/generate_lake_bed.py` |
| `heightmap_preview.png` | Committed binary asset — 128×128 downsample of `heightmap.png` (Pillow `LANCZOS`), used only by `assembly.scad` |
| `heightmap.json` | Sidecar metadata — `elev_min_m`, `elev_max_m`, `elev_range_m`, bbox params, source attribution |
| `lake.parameters.json` | Parameter manifest — exposes `lake_level_m`, `model_size_mm`, `base_thickness_mm` |
| `terrain.parameters.json` | Parameter manifest — exposes `snow_line_m`, `z_exaggeration`, `model_size_mm`, `base_thickness_mm` |
| `snow.parameters.json` | Parameter manifest — exposes `snow_line_m`, `z_exaggeration`, `model_size_mm` |
| `meta.json` | Project metadata (description, tags, difficulty, version 1.3.0, `assembly` composite descriptor) |
| `README.md` | Landmarks, multi-material split guide, lake/snow tuning, data source, regeneration commands |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Three-part split**: The three parts exactly partition the original solid with
no overlap and no gap. `terrain.scad` = `terrain_solid` minus the lake footprint
minus everything above `snow_line_m`. `snow.scad` = `terrain_solid` intersected
with everything above `snow_line_m`. `lake.scad` = lake insert up to the water
surface. All four files — like every source in the repo — stay in OpenSCAD's
native Z-up, so the three parts remain co-registered and the thumbnail agrees
with the client-side composite.

**Composite assembly preview**: `assembly.scad` exists only to produce the
gallery thumbnail PNG — a prior version tried to ship it as a real, viewer-
loaded merged STL, but the full-resolution union was heavy enough to freeze
a CI runner (issue #272) and was too large for browsers to load on the
gallery page. The interactive viewer instead composites the three already-
printable part STLs client-side (each in its declared colour, no offset
needed since they share the same footprint and origin) — see
[web-viewer.md](web-viewer.md#composite-multi-colour-assembly-previews).

**Snow**: uses a single global elevation cut — all terrain above `snow_line_m`
(default 1300 m) is capped everywhere on the map. The valley floor stays bare;
every alpine massif above the line gets a cap. (~16% of the model lies above
1300 m.) Tuning is done by changing `snow_line_m` in `_ski_fields.scad` and
previewing with `--export-format csg`.

**Lake**: `lake_bed.png` encodes an estimated sloped basin so banks incline
believably rather than dropping straight down. The bed depth grows with distance
from the nearest shore, reaching full depth `--bank-run-mm` (default 5.5 mm)
offshore. Bbox edges count as lake-continues (deep), so only true internal
shores get the incline. The slope is shallow enough that the narrow SW neck of
the terrain stays a single connected solid at the model bottom — `lake.scad` and
`terrain.scad` interlock with no overlap.

**Important z_scale detail**: OpenSCAD's `surface()` maps an 8-bit PNG's 0..255
grey range to height 0..100 (not 0..255). The library uses `z_scale = z_mm_total / 100`
(not `/255`) so renders achieve the stated `z_exaggeration` and `elev_to_z()`
agrees with the actual surface height. Using `/255` would put the snow-line plane
above the terrain peaks, rendering the snow part empty.

When the heightmap is regenerated, update `elev_min_m` and `elev_range_m` in
`_ski_fields.scad` from the sidecar JSON, then regenerate `lake_bed.png` with
`scripts/generate_lake_bed.py` (see `README.md` for commands).

### pi-rack-shelf/

A 2U 19-inch rack shelf that holds four cased Raspberry Pis standing on their
long edge. The Pi case is a generic 66 x 30 x 94 mm (`pi_case_w`,
`pi_case_h`, `pi_d`). The shelf prints as two 241.3 mm halves, split at the
centre, that fit the 256 mm Bambu Lab A1 bed and bolt together.

| File | Role |
|------|------|
| `_pi_rack_shelf.scad` | Shared library — `$fn = 64`, all parameters, layout asserts, modules `side_wall()`, `rack_slot()`, `hex_prism()`, `window_cutter()`, `pi_slot_add()`, `pi_slot_cut()`, `rear_wall_cut()`, `shelf_half()` and the two part modules; no top-level geometry |
| `pi_rack_shelf_2u_pi.scad` | Renderable — left half, four Pi slots |
| `pi_rack_shelf_2u_tray.scad` | Renderable — right half, a plain boxed tray with a 14 mm front lip and a full-height ear |
| `pi_rack_shelf_2u_pi.parameters.json` | Customizer manifest — `pi_fit`, `window_sill`, `window_inset`, `vents`, `face_t`, `floor_t`, `box_wall_h` |
| `pi_rack_shelf_2u_tray.parameters.json` | Customizer manifest — `vents`, `lip_h`, `face_t`, `floor_t`, `wall_t`, `box_wall_h` |
| `meta.json` | Project metadata (hero `pi_rack_shelf_2u_pi.stl`, M4 joint and M6 cage-nut hardware, `mating_pairs` for the two halves) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

**Coordinates.** Z-up as mounted. X runs left to right seen from the rack
front and is centred on the rack; the faceplate front is y = 0 and the shelf
runs back along +Y; the floor underside is z = 0. Every half is modelled in its
assembled position, so `mating_pairs` checks the real joint, and prints
floor-down as exported with no supports: the cantilevered floor is loaded
along its layers, the port windows have 45 degree top corners so their printed
bridge stays short, and the 7 mm ear slots bridge unaided.

**Rack.** EIA-310: a 482.6 mm faceplate, `panel_h = 2 * 44.45 - 0.8`, and
two 10.5 x 7 mm horizontal slots per U per ear on 465.1 mm centres. The body
behind the faceplate is 446 mm wide, 2.4 mm inside the 450.85 mm rail opening
per side. Depth is 160 mm.

**Box.** Both halves are boxed. The outer side wall and joint flange stay full
panel height for `gusset_run` behind the faceplate and then slope to
`box_wall_h` (40 mm) at the rear, where a full-width rear wall of the same
height closes the shelf. The flange doubles as the centre gusset carrying the
cantilever. The tray keeps its `lip_h` (14 mm) front lip and full-height ear.

**Joint.** The flanges face each other `2 * joint_gap` (0.2 mm) apart at the
centre split. Three M4 x 12 bolts pass through them: two at `bolt_front_y` (at
`bolt_zs`) and one at `box_wall_h / 2`. Heads and washers bear on the left half's
4 mm flange; nuts sit in hex traps in the right half's 6 mm flange. The Pi half
keeps at least `bolt_head_clear` (10 mm) of floor between its flange and the
last slot's fin for the heads, because the front bolts sit at Pi height.

**Pi slots.** The Pi half has `pi_count` (4) slots, each `pi_slot_w` =
`pi_case_h + 2 * pi_fit` = 31 mm wide (`pi_count` is asserted 1 to 4). The
`pi_count + 1` air gaps are equal: between neighbouring slots' fins and
between the end slots and the side wall and flange. The library asserts the
gap is at least `min_air_gap` and `bolt_head_clear` (10 mm). Each slot has
front and rear retaining fins `fin_t` thick, `fin_h` (25 mm) tall and
`fin_seg_l` (30 mm) long, with the middle left
open, and rear stop tabs leaving an `sd_gap` (30 mm) for SD-card access. The
faceplate window's rim (`window_sill` below, `window_inset` each side) is the
front stop. Each slot has its own tall port window with 45 degree top corners
and, with `vents`, obround floor vents along Y. The rear wall has a
`rear_notch_w` x `rear_notch_d` cable notch open at the top and, with `vents`,
two vertical obround `rear_vent_w` x `rear_vent_l` slits below it per slot; the
tray's rear wall gets the same slits spread across its width with `vents`.

**Open top and headroom.** The cable side (USB-C power, micro-HDMI) faces up
and nothing goes over the Pis. Panel height less floor less case width leaves
about 19 mm of headroom above a standing Pi. That is enough because the
plugs are right-angle types, whose bodies stand only a few millimetres proud
of the case before the cable turns sideways. The library asserts at least
`min_headroom` (15 mm), and `scripts/test_pi_rack_shelf.py` checks every
customizer range corner against that and the other layout asserts. The
`box_wall_h` manifest minimum is the smallest value that passes at the
thickest floor, and a unit test ties the two together.

**Assumptions to confirm on the first print.** USB-C and micro-HDMI are
assumed to sit on the long edge that ends up on top, with the ports at least
3 mm above the case bottom edge and 2 mm in from each side (`window_inset`), so the window rim
stops the case without blocking a plug.

### power-workshop/

Replacement parts for the Fisher-Price Power Workshop toy. All attachments
share a common square-peg connection that plugs into the power handle.

| File | Role |
|------|------|
| `_connection.scad` | Shared library — male (shaft, collar) and female (square socket) connection modules, shared tooth profile, and all connection parameters (no top-level geometry) |
| `CONNECTION_SPEC.md` | Caliper measurements for the square-peg attachment interface |
| `drill_bit.scad` | Renderable — drill bit with spiral flutes and cog teeth |
| `drill_socket.scad` | Renderable — drill socket adapter: hollow body (2mm walls, 21.5mm ID), 24 bevel teeth, 2mm axial stand-off ring cavity at body base (`socket_boss_gap`), radial ring cavity between socket boss (16mm OD) and body inner wall, female square socket (21mm deep), internally extended collar |
| `DRILL_SOCKET_SPEC.md` | Caliper measurements for the drill socket adapter |
| `flathead_attachment.scad` | Renderable — flathead screwdriver attachment |
| `screwdriver_handle.scad` | Renderable — manual handle with square socket (female end, via shared library) |
| `test_male.scad` | Renderable — male connection only (shaft + collar), for test printing fit |
| `test_female.scad` | Renderable — female socket in a short cylinder, for test printing fit (via shared library) |
| `meta.json` | Project metadata (description, tags, version 1.1.0, difficulty: intermediate, `complex_interior: true`, `mating_pairs: [[test_male.stl, test_female.stl]]`) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |
| `images/`, `Screenshot 2026-02-22 at 18.00.38.png` | Reference photos |

#### Shared Connection Pattern

`_connection.scad` defines both sides of the square-peg interface: the male
connection (shaft with snap groove, collar) and the female connection (square
socket with snap ridge). All power-workshop files that need the connection do
`include <_connection.scad>` and build their unique geometry on top.
Caliper measurements are documented in `CONNECTION_SPEC.md` alongside the
source code.

Each renderable attachment assembles as a top-level `union()` of `sq_shaft()`
+ `collar()` (provided by `_connection.scad`) plus the file's own geometry
modules (e.g., `shaft()`, `flathead_blade()`). New attachments follow this
same composition pattern and only add geometry above the collar.

#### Beveled Transitions

All connection transitions use `hull()` between thin extrusions at different
Z-heights to create smooth tapers instead of sharp 90-degree steps. This applies
to four areas:

- **Tip bevel** (`tip_bevel = 0.8`): The shaft tip starts at `groove_sq` width
  (6.3 mm) at z=0 and widens to full `shaft_sq` (8.2 mm) over 0.8 mm, creating
  a tapered lead-in that guides insertion into the female socket. This replaced
  the earlier `sq_chamfer()` conical subtraction.
- **Groove bevels** (`groove_bevel = 0.8`): Both ends of the snap groove taper
  between `shaft_sq` and `groove_sq` over 0.8 mm.
- **Collar bevel** (`collar_bevel = 2.0`): The transition from square shaft to
  round collar tapers over 2 mm using a hull from a square extrusion to a
  cylinder.
- **Corner rounding** (`corner_r = 1.0`): Male shaft cross-sections use
  `_shaft_profile()` — a rounded square produced by the `offset(r)/offset(delta)`
  technique — to match the naturally rounded corners of injection-molded originals.
  This reduces the effective diagonal so the shaft clears the female socket's
  corner-only snap ridge during insertion. The female socket intentionally
  retains sharp `square()` corners — the socket defines a subtracted void
  where sharp corners provide the clearance needed for the rounded shaft.
- **Lead-in chamfer** (`socket_lead_in = 1.2`): The socket opening tapers
  inward over 1.2 mm using `linear_extrude` with a `scale` parameter (rather
  than the `hull()` technique), reducing catching during shaft insertion.
- **Ridge bevels** (`ridge_bevel = 0.8`, in `_connection.scad`): The female
  socket's internal snap ridge uses a corner-only octagonal profile (see
  `_ridge_profile()`) — both ends taper between `socket_size` and the octagonal
  ridge over 0.8 mm. A full-perimeter ridge would create too much interference
  for rigid 3D-printed plastic (unlike the original injection-molded toy that
  flexes); the octagonal profile concentrates interference at the four corners
  only, allowing the shaft to push past with moderate force.

The `hull()` technique works by hulling two paper-thin extrusions (`0.01` mm)
at different Z positions with different cross-sections, producing a smooth
linear transition between them.

#### Drill Socket Connection Overrides

`drill_socket.scad` overrides key connection parameters for its smaller male end
(`shaft_sq=6.5mm` vs standard 8.2mm; `collar_diameter=9.5mm` vs standard 12.5mm)
and its deeper female socket (`socket_depth=21mm` vs standard 13mm;
`ridge_pos=15.35mm` vs standard 7.35mm). The `ridge_pos` override is required
because the standard value (7.35mm from the opening) lands inside the 13mm nose
bore subtraction, which erases the snap ridge entirely. At 15.35mm the ridge sits
in the body+boss zone below the nose bore and aligns with the drill bit's groove
when the bit is fully seated.
The custom `ds_shaft()` has **no snap groove and no tip bevel** — the part retains
mechanically in the drill press housing, not via snap-fit. The custom `ds_collar()`
extends the collar cylinder internally through the flange and body zones all the way
to the bevel teeth base, providing structural continuity without a separate bridging
piece. Inside the hollow body (`body_inner_d=21.5mm`, `body_wall=2mm`), a
`socket_boss_d=16mm` cylinder provides solid walls for the female square socket.
The boss starts 2mm above the flange top (`socket_boss_gap = 2`), leaving a
2mm-tall axial ring cavity at the body base (full 21.5mm inner diameter, no boss
yet) for the drill housing to seat into. Above the stand-off, the boss creates a
radial annular void between its 16mm OD and the 21.5mm body inner wall. These are
two distinct cavities: the axial stand-off gap at the base and the radial void
around the boss column.
The bore (`bore_d=4mm`) extends from the bottom face through the shaft and collar,
continuing 1.5mm above the flange base within the flange (`bore_extra=1.5`). The
collar cylinder provides solid material through this zone; the bore remains clear
of the socket (socket bottom is at z=24.5, bore top at z=21.0).

### resistor-storage-box/

An open-top box, sized to the issue's 10 x 7 x 7 cm envelope, that files
resistor-kit bags on edge like index cards rather than dumping them loose.
A separate push-on lid closes it once the bags are loaded.

| File | Role |
|------|------|
| `_resistor_storage_box.scad` | Shared library — `$fn = 64`, all parameters, modules `rbox()` (rounded-rectangle prism), `scoop_cutter()`, `resistor_box()`, `resistor_box_lid()`; no top-level geometry |
| `resistor_box.scad` | Renderable — open-top box with a thumb scoop in each end wall; prints floor-down, no supports |
| `resistor_box_lid.scad` | Renderable — flat lid with an inner locating lip; modelled top-face-down so it also prints flat, no supports |
| `resistor_box.parameters.json` | Customizer manifest — `outer_l`, `outer_w`, `outer_h`, `wall`, `floor_t`, `corner_r`, `scoops`, `scoop_w`, `scoop_depth` |
| `resistor_box_lid.parameters.json` | Customizer manifest — `outer_l`, `outer_w`, `wall`, `corner_r` (shared with the box), `lid_t`, `lip_h`, `lip_t`, `lid_clearance` |
| `meta.json` | Project metadata (description, tags: electronics/organizer/storage/workshop, difficulty: beginner, version 0.1.0; no `mating_pairs` — the lid's as-rendered pose is its print pose, not its fitted pose) |
| `dependency-graph.md` | Auto-generated `include` dependency graph |

Bags stand on their 100 mm edge along `outer_l` and file across the ~67 mm
cavity width, the way index cards stand in a card box; a 25-value 1/4 W kit at
roughly 2.6 mm per bag fills that width with no divider ribs. Ribs were
rejected because at that pitch they would consume the cavity width they are
meant to organize; the plain cavity is the "better" storage the issue asked
for.

Each end wall (the `outer_w` x `outer_h` faces) carries a U-shaped thumb
scoop — a horizontal round-bottomed cutout `scoop_w` wide reaching
`scoop_depth` below the rim — so a single bag's end can be pinched and lifted
out without disturbing its neighbours, and so a thumb can push the fitted lid
up from below. Set `scoops` to `false` for a plain wall.

The lid is a `lid_t` plate carrying an inner locating lip that drops `lip_h`
into the cavity with `lid_clearance` per side; an inner lip keeps the lid's
footprint identical to the box's rather than growing it with an outer skirt.
`outer_l`, `outer_w`, `wall` and `corner_r` are shared between the two
manifests — change them on both the box and the lid, or the lid will not fit.

### scanning-rig/

A fully-printed photogrammetry rig for scanning small objects with a phone
camera — no bearings, bolts, or other hardware required (the issue #343
request explicitly allowed adding bearings "if needed"; the shipped design
doesn't need them). Two independent parts: a hand-rotated **turntable** (base
+ platter riding on a printed 45-degree V-groove race, held concentric by a
centring spindle) and a **generic leaning phone stand** (parametric slot
width, default sized to fit an iPhone 15 Pro bare or in a case).

| File | Role |
|------|------|
| `_scanning_rig.scad` | Shared library — `$fn = 64`, all parameters, modules `turntable_base()`, `turntable_platter()`, `stand_profile()`/`notch_profile()`/`phone_stand()`; no top-level geometry |
| `turntable_base.scad` | Renderable — base plate with V-ridge race, centring spindle, and an index pointer on the exposed rim; prints as-is, Z-up, no supports |
| `turntable_platter.scad` | Renderable — platter with underside V-groove, spindle clearance bore, rim finger-grip scallops, and numbered rotation tick marks; prints as-is, top face up (groove-side down), no supports |
| `phone_stand.scad` | Renderable — leaning phone cradle; single side profile `linear_extrude()`d along Z, print-oriented as authored (see below) |
| `rig_link.scad` | Renderable — collar + spar + low rail that ties the turntable base to the phone stand (issues #434, #468, see below); the collar bore carries two keys that lock into notches in the base rim; authored about the platter axis, not its own centroid |
| `scan_boost.scad` | Renderable — setback plinth that stands on the desk behind the rig link's rail and carries the rig's only stand pocket, set back and pitched nose-down, at its own baseline `boost_floor_h` (issues #436, #444, #468, see below) |
| `scan_riser.scad` | Renderable — optional height/angle correction that drops into the scan boost's existing pocket and re-presents an identical one `riser_h` higher, for the phone stand to drop into instead (issue #468 review, see below) |
| `scan_setback.scad` | Renderable — optional spacer that straddles the rig link's rail and presents a matching rail `setback_shift` further back, so the scan boost's own saddle grips it and the whole boost moves back (issues #465, #468, see below) |
| `scanning_rig_assembly.scad` | Renderable — preview-only assembly (platter dropped onto the base with a display-only gap, `rig_link()`, `scan_boost()` behind the rail, `scan_riser()` dropped into the boost's pocket, phone stand dropped into the riser's tilted pocket via `boost_local()`); the inner `rotate([90, 0, 0])` on `phone_stand()` stands the stand up and keeps the assembly internally Z-up-consistent. The boost is always fitted, because since #468 it is the rig's only stand mount |
| `scanning_rig_setback_assembly.scad` | Renderable — preview-only assembly, `scanning_rig_assembly.scad` with the spacer fitted and the boost/riser translated `setback_shift` further back |
| `turntable_base.parameters.json` | Customizer manifest — `base_d`, `race_r`, `spindle_d`, `foot_pads` |
| `turntable_platter.parameters.json` | Customizer manifest — `platter_d`, `race_r`, `spindle_d`, `race_clear`, `bore_clear`, `tick_count`, `numerals` |
| `phone_stand.parameters.json` | Customizer manifest — `slot_w`, `lean`, `stand_w`, `backrest_h`, `lip_h`, `foot_rear` |
| `rig_link.parameters.json` | Customizer manifest — `rail_len`, `rail_w`, `rail_h`, `stand_gap`, `base_d`, `collar_wrap`, `link_clear` (deliberately no key parameters — see below) |
| `scan_boost.parameters.json` | Customizer manifest — `boost_floor_h`, `boost_setback`, `boost_tilt`, `rail_w`, `rail_h`, `boost_clear` (deliberately no `foot_rear`/`dock_clear`/`stand_w` — see below) |
| `scan_riser.parameters.json` | Customizer manifest — `riser_h` only (deliberately no wall/kerb thickness — see below) |
| `scan_setback.parameters.json` | Customizer manifest — `setback_shift`, `setback_clear`, `rail_w`, `rail_h` |
| `meta.json` | Project metadata (description, tags: photogrammetry/scanning/utility/desk, difficulty: beginner, version 3.0.0, `mating_pairs`: `[[rig_link.stl, turntable_base.stl], [scan_boost.stl, rig_link.stl], [scan_setback.stl, rig_link.stl]]` — `scan_riser.stl` deliberately excluded, see below — `printing_notes`: support-free orientations, groove lubrication, slot-width tuning, landscape-scan overhang tip, camera centring and elevation, tick-numeral engraving depth, rig-link bed size and keyed drop-in assembly, anti-slip pad recesses, scan-boost fit/size/stability, scan-riser fit and elevation, scan-setback fit and size) |
| `dependency-graph.md` | Auto-generated `include` dependency graph — every renderable includes `_scanning_rig.scad` |

**Turntable fit**: the platter's V-groove is the ridge triangle grown by
`race_clear` (0.3mm default) on both flanks, so the pair contacts on the
45-degree flanks only, `race_clear / sqrt(2)` (~0.21mm) apart — locating the
platter concentrically without binding. `race_r` and `spindle_d` must match
between `turntable_base.scad` and `turntable_platter.scad` (both customizer
manifests expose them for that reason). `platter_t` (8mm) is deliberately
**not** exposed in the customizer: below ~6mm the groove would break through
the platter's top face. `tick_count` rotation ticks on the platter (24 =
15-degree steps, one widened as the 0-degree reference) line up against a
fixed index pointer on the base rim, so a scan can be stepped through even
angular increments by hand.

**Numbered ticks (issue #432)**: the platter rim texture — evenly-spaced
ticks and knurl — is rotationally *periodic*, so it maps onto itself when the
platter is stepped by one tick, and step-and-hold photogrammetry frames alias
against it (tooth N matches tooth N+1) instead of registering real rotation.
On real captures (issue #414) this collapsed COLMAP's sparse reconstruction: a
hold-only frame selection registered 2/47 frames, and a hybrid selection
fragmented the model into 5 pieces. Each tick `i` is now engraved with the
numeral `i + 1`, 0.5mm deep, just inside the tick band — breaking the
periodicity (every angular sector is visually unique) and letting the
operator read the current increment directly. Numerals are built from
hand-rolled 7-segment strokes (`digit_2d`/`number_2d`/`platter_numerals_2d` in
`_scanning_rig.scad`) rather than `text()`, because the deployed
openscad-wasm customizer ships no font bundle and `text()` would silently
drop the numerals from any customizer download while still rendering them in
CI's native-OpenSCAD STL (see `scripts/test_scad_fonts.py`). At a crowded
`tick_count` the ring automatically thins to every `numeral_every`-th tick so
labels don't overlap.

**Rig link (issue #434)**: `scripts/scan_masks.py` confirms one platter
ellipse against the first frame of a capture and applies it to every frame,
so the whole masking design assumes the turntable base never moves. Operator
feedback (issue #414) found that hand-turning the platter tends to drag the
238mm base a few millimetres across the desk — at 4K's ~12 px/mm, a 2-3mm
slide shifts the rim 25-35 px, silently corrupting masks for every frame
captured after the slide. `rig_link.scad` fixes this structurally by tying
the base to the phone stand so they move as one rigid assembly: if the whole
rig slides, the phone (and camera) slides with it and the ellipse stays
valid. Both ends are drop-in captures — neither `turntable_base.scad` nor
`phone_stand.scad` changes shape. The collar wraps `collar_wrap` (200
degrees by default, must stay > 180) around the base rim: past 180 degrees
the wrap gives in-plane form closure, so the base can only be lifted
straight up out of the collar, never slid out sideways, while its 160-degree
mouth (facing away from the stand) leaves the platter reachable by hand. The
link's far end is a low open-top rail (`rail_w` wide, `rail_h` tall) that the
scan boost's saddle drops over; the link carries no stand pocket of its own
(#468). `rig_link.scad` is
deliberately authored about the platter axis rather than its own centroid,
so it renders in assembled position against `turntable_base.stl` for CI's
`mating_pairs` interference check; the viewers call `geometry.center()`, so
the off-centre origin is invisible there. The link must never connect to the
platter itself — only the base and the stand — so the platter stays free to
turn by hand.

**Scan boost (issues #436, #444, #468)**: a removable plinth that stands on
the desk directly behind the rig link's rail and carries the rig's only
drop-in stand pocket, set back behind that rail (`boost_setback`), raised to
an absolute height above the desk (`boost_floor_h`) and pitched nose-down
toward the turntable (`boost_tilt`). It is located by a saddle: a cross wall
that butts the rail's rear face, fixing the camera distance, and two arms
that hug the rail's outer side walls, fixing Y and blocking yaw. Since #468
the link has no dock to fall back on, so the boost is always fitted;
`boost_setback` defaults to 26mm, measured behind the rail's rear face
(`rail_x1`) — the pocket front position feeds `cam_run0` directly (see
below), so its effect on the camera's horizontal distance is tracked there
rather than as a frozen x coordinate here. `boost_floor_h` defaulted to 45mm
pre-#486 — the pre-#468 height (old `stand_lift` 25 plus `boost_lift` 20) an
already-printed boost was built to — and is now 90mm (#486; see
`cam_rise0`/`cam_run0` below). An earlier #468 draft made this an absolute-height
elevation control and defaulted it to 150mm, but that redesigns the plinth
itself (roughly double the height, a different print entirely), obsoleting
whatever boost a user already has; a review of that draft asked to keep
reusing the existing part and add a separate piece for the elevation
correction instead — see **Scan riser** below.

An earlier version of this part plugged into a dock pocket rather than
standing on the desk, but that construction cannot be stretched to this much
setback: the loaded stand's centre of mass would land well behind the rig's
own desk footprint, and the plug's few millimetres of engagement cannot
resist that tipping couple — it would rock back and lift out. Reaching the
desk from behind the link also makes any downward-facing plug an unprintable
floating island once the print's lowest plane becomes the desk instead of the
plug's underside. So the boost stands on the desk on its own footprint,
located rather than loaded by the saddle. `boost_setback` is now measured
from the rail's rear face, which is also where the plinth's own front face
lands, so its only floor is `boost_clear + boost_wall` (~3.35mm at the
defaults) and the manifest can start it at 10mm. `pocket_x`/`pocket_y` are
still sized by `foot_rear`, `stand_w` and `dock_clear`, none of which the
boost's manifest exposes — deliberate, and worth keeping that way, since a
customized pocket that no longer matches the printed stand is a silent trap
rather than an assert.

The hollow core narrows through a corbelled ledge (the same trick
the dock used) to a tilted pocket that takes the phone stand's foot. The
corbel is cut in the pocket's tilted frame, so its inset and rise are not
equal the way an untilted corbel's would be: insetting `boost_ledge` over
an equal rise would be 45 degrees locally but `45 + boost_tilt` from vertical
globally — a 65-degree overhang inside a closed cavity at the default tilt.
The rise is stretched to `boost_ledge * tan(45 + boost_tilt)`
(`boost_corbel_rise`) instead, which lands the cavity's rear face at exactly
45 degrees off the print bed at any tilt. For the same reason the core's
lower hull starts no further forward than a 45-degree run down from the
corbel's front lip (`boost_core_x0`): at large setbacks the plinth outruns
the pocket, and the nose is left solid rather than roofed by a near-flat
ceiling. At the shipped defaults that clamp is inactive (`boost_lip_x -
boost_lip_z` = 181.4mm, well forward of `boost_core_x0` = 229.85mm), so the
plinth stays a shell — the margin is about 48.5mm at the shipped 90mm default
and shrinks as `boost_floor_h` decreases, because a lower floor pulls
`boost_lip_z` up toward `boost_core_x0`; drop `boost_floor_h` toward the
manifest's 25mm floor and the clamp goes active. Gravity settles the tilted
foot against the pocket's downhill (front) kerb wall, with the fore-aft slack
landing at the rear. The boost must never link to the platter — only to the
rig link's rail and the phone stand's foot — so the platter stays free to
turn.

**Scan riser (issue #468 review)**: a #468 draft made the scan boost's own
`boost_floor_h` the camera-elevation control and defaulted it to 150mm to
clear the `ry/rx >= 0.64` floor (see below) — but that redesigns the plinth
itself, and a reviewer asked to keep reusing whatever boost is already
printed rather than obsolete it. The riser is a second, separate piece that
does the elevation correction instead: it drops into the boost's *existing*
foot pocket, in exactly the footprint and at exactly the fit the phone
stand's own foot has there today (same `dock_clear` per side, same 1mm proud
of a kerb), and re-presents an identical pocket `riser_h` further up — the
phone stand then drops into the riser's pocket instead of the boost's. The
boost does not change shape at all.

Unlike `boost_floor_h`, which is a pure vertical lift, `riser_h` is measured
along `boost_local()`'s already-tilted local Z, so it also pulls the camera
slightly closer to the turntable as it rises (`riser_h * sin(boost_tilt)`)
while lifting it (`riser_h * cos(boost_tilt)`) — `riser_checks()` echoes the
combined prediction, factoring both terms in, alongside `boost_checks()`'s
boost-alone figure. The riser is solid apart from its own top pocket, unlike
the boost's shelled, corbelled plinth: shelling it the same way would need a
floor plate roofing its own cavity over the tower's full footprint with
nothing under it — an unsupported bridge, not a corbel, since (unlike the
boost's core, which stays open all the way down to the desk) the riser's
cavity would be fully enclosed. Slicer infill settings, not this source
model, are what actually control how much plastic a solid region prints
with. It is authored in its own flat frame rather than `boost_local()`'s
tilted one — the boost's pocket floor is already flat *within* that tilted
frame, the same reason the phone stand's foot drops in flush today, so a
flat-bottomed riser seats against it at any `boost_tilt` and still prints
upright rather than at `boost_tilt` off the bed. `scan_riser.stl` is
deliberately absent from `meta.json`'s `mating_pairs`, for the same reason
`phone_stand.stl` is: both are authored in their own local frame rather than
the rig's shared assembly frame, so CI's interference check — which compares
mating STLs as exported, assuming a shared frame — cannot check them.

**Scan setback spacer (issues #465, #486)**: framing tests at the boost's
120mm setback originally showed the (then) 150mm platter spanning ~77% of a
4K portrait frame with the base plate clipped at both edges, and a tube-sized
object touching the frame edge at some rotation angles. The setback spacer is
a piece that inserts between the rig link's rail and the boost: it straddles
that rail the same way the boost's own saddle does, and re-presents an
identical rail (`rail_w` wide, `rail_h` tall) `setback_shift` further back, so
the boost's existing saddle grips the spacer's rail instead of the link's,
unchanged. Dropping the boost onto the spacer therefore moves the whole
boost — and the camera — rearward by exactly `setback_shift` at unchanged
height and pitch. At the 222mm platter (#486) `setback_shift` defaults to
135mm and is no longer optional equipment — see **Bed-limited sizing** and
**Framing is a constraint, not a comment** below. The spacer carries no load
of its own — the rig link and the boost both stand on the desk under their
own weight — its only jobs are fixing the boost's distance with a hard butt
joint at the rail's rear wall, and keeping the boost coupled to the link so
the whole rig still slides as one rigid body and `scan_masks.py`'s single
fixed platter ellipse (issue #434) stays valid.

**Anti-rotation keys, low rail, and camera elevation (issue #468)**: three
defects reported from real use.

The collar was a plain 200-degree arc around a plain cylindrical rim, so
although the base could not be *lifted* or *slid* out, it was free to *spin*
inside the collar. Hand-turning the platter twists the base with it, which
swings the index pointer off the rig axis and rotates the base annulus that
`scan_masks.py`'s fixed ellipse assumes is static. The base rim now carries
two notches and the collar bore two matching ribs, both derived from the same
`key_angle`/`key_w`/`key_depth`/`key_clear` variables in `_scanning_rig.scad`
and exposed in *neither* customizer manifest, so the two halves cannot drift
apart. They sit at ±60 degrees off +X, well inside the collar's wrap and
clear of the index pointer at 0 degrees; the rib is `key_clear` (0.35mm)
narrower than the notch on each tangential face and `link_clear` (0.4mm)
outboard of the notch floor radially. Because the notches are prisms through
the full plate thickness, the base still lifts straight out. The keys line up
at exactly one rotation, which is also the rotation that puts the pointer on
the rig axis, so the assembly is self-indexing. `link_checks()` asserts that
the keys stay inside the collar's wrap and that the notch floor stays outside
the platter rim.

The link's stand dock — a 97 x 87 x 30mm hollow plinth — is replaced by
`rig_rail()`, a 40mm-wide, 12mm-tall open-top channel. The dock's pocket was
never used: since #444 the stand always mounts on the scan boost, so the dock
was carrying a 30mm-tall empty box through the near field of every capture.
`rail_len` is 97mm precisely so the rail's rear face stays at x = 226.5mm,
where the dock's was — that face is the boost's stop, so the camera's
horizontal distance is unchanged. The rail is open-topped so nothing bridges;
do not close it with a lid. One accepted consequence: the boost's and
spacer's saddle engagement drops from 30mm to `rail_h` (12mm). Yaw is still
blocked by `boost_grip` (40mm) against `boost_clear` and the desk still
carries the load, so the rail only locates — but the boost does lift off it
more easily than before.

Camera elevation had collapsed to ~21 degrees once the #465 spacer was
fitted, and that turned out to break scans outright rather than merely soften
them. On a step-and-hold capture of uniform-grey pliers (verified ellipse
`1095,1531,820,300`, inked platter numerals), `--capture-mode continuous`
registered 18 of 150 frames and fragmented into 7 models, and
`--capture-mode holds` registered 2 of 54 — the pre-numeral aliasing
signature. Near edge-on the platter's numerals foreshorten to nothing,
leaving only the rotationally-periodic knurl to match against. A
feature-rich object survives this (a toothpaste tube scanned 150/150 in the
same session); a plain one does not. So `ry/rx >= 0.64` is a hard floor the
shipped defaults must *land* at, not a range they must merely allow.

The rig's own dimensions give a calibrated model. With the phone's rear
camera `cam_z_lead` (96mm) up the backrest's inner face and `cam_x_lead`
(6mm) behind the boost's pocket front, the camera sits `cam_rise0 =
boost_floor_h + cam_z_lead - base_t - platter_t` mm above a platter top 14mm
above the desk (`base_t + platter_t` is unchanged at 6 + 8), and `cam_run0 +
setback_shift` mm out from the platter axis (`cam_run0 = boost_x0 +
cam_x_lead`) — for the boost alone, with no riser fitted, `setback_shift = 0`.
At the shipped `boost_floor_h = 90`, `cam_rise0` is 172mm and `cam_run0` is
258.5mm, giving `atan(172/258.5)` = 33.6 degrees, `ry/rx` 0.554. Both
`cam_run0` and `cam_rise0` are declared right after `boost_x0` in
`_scanning_rig.scad` precisely so a change to `boost_x0` or `boost_floor_h`
propagates automatically — the pre-#486 version of this model froze the
run at a literal `222.4`, which is exactly the staleness that let the #486
platter scale-up outgrow the frame silently (see **Framing is a constraint,
not a comment** below).

The riser adds `riser_h` along `boost_local()`'s tilted local Z rather than a
plain vertical lift, so it changes both terms: height gains
`riser_h * cos(boost_tilt)` and distance loses `riser_h * sin(boost_tilt)` —
`elevation = atan((cam_rise0 + riser_h * cos(boost_tilt)) /
(cam_run0 + setback_shift - riser_h * sin(boost_tilt)))`, echoed by
`riser_checks()` alongside `boost_checks()`'s boost-alone figure, both now
also echoing `cam_frame_frac()` — the fraction of frame width the platter
fills.

| Config | `riser_h` | distance | slant range | elevation | `ry/rx` | platter/frame |
|---|---|---|---|---|---|---|
| boost alone, no spacer, no riser | — | 258.5 | 310.5mm | 33.6° | 0.554 | 94% |
| boost + riser (new default) | 140 | 210.6 | 369.5mm | 55.2° | **0.822** | 79% |
| boost + riser + spacer @ 135 (shipped) | 140 | 345.6 | 460.0mm | 41.3° | **0.660** | 63% |
| boost + riser + spacer @ 150 (manifest max) | 140 | 360.6 | 471.4mm | 40.1° | 0.644 | 62% |

Boost alone, with no riser, sits under the 0.64 floor at any setback — the
riser is not optional equipment for a usable capture. `riser_h` (40-170mm) is
the elevation control the customizer exposes, default 140; `boost_floor_h`
(25-110mm, default 90) is the plinth's own baseline height. The 300mm-ish
total camera height the 222mm platter needs is deliberately split between
these two rather than put entirely into one part: a riser tall enough to do
the whole job alone would be roughly 200mm on a 96mm x 86mm footprint — an
increasingly top-heavy tower for that footprint, more easily knocked
mid-capture — whereas spreading the height into the wide, desk-borne
`scan_boost` plinth as well keeps `riser_h` inside its existing manifest
ceiling.

`setback_shift` defaults to 135mm and, at the 222mm platter, is mandatory
rather than optional: without it boost + riser alone fills 79% of the frame
width, an object cannot clear the frame edge through a full rotation, and
`ry/rx` (0.822) is well past the point where headroom to spare stops
mattering — the platter itself, not the ring, becomes the binding constraint.
With the spacer at 135mm the platter fills 63% of the frame — parity with
what the 150mm platter had pre-#486 — at `ry/rx` 0.660, still comfortably
above the 0.64 floor. `boost_checks()` and `riser_checks()` both `echo()`
their predicted elevation, `ry/rx` and frame fraction at render time, so a
customizer download or a CI log says what geometry was actually asked for.
The model is fitted to a single measured ellipse, so treat the echoes as
predictions and confirm against a fresh `roi-preview.jpg`; if they land well
off, the `cam_z_lead`/`cam_x_lead` camera-position assumptions are the terms
to re-fit.

**Bed-limited sizing (issue #486)**: the platter and base are sized to the
largest turntable that fits a 250mm bed, not to any margin above it. The
constraint chain, in order: `rig_link`'s collar OD is `base_d + 2 *
link_clear + 2 * collar_wall`, which must clear the 250mm print bed —
238 + 2(0.5) + 2(4) = 247.0mm at the shipped `base_d`. The link's actual
footprint is slightly larger still once the rail and collar mouth are
accounted for: 247.95 x 246.88mm, measured on the exported STL, leaving
about 4mm clearance per side on a Bambu Lab A1's 256 x 256mm plate — no
skirt, brim, or slicer exclusion margin fits inside that. The base rim must
also stay 8mm proud of the platter for the index pointer, which spans
`base_d/2 - 2` to `base_d/2 - 7`; at `base_d = 238` that is 117 down to
112mm, so `platter_d` must be 222mm, not simply `base_d - 12`. Every other
turntable dimension (`race_r`, `race_clear`, `spindle_d`, `grip_flutes`,
`foot_pad_r`, `key_w`, `key_depth`, `link_clear`, the numeral parameters) is
derived from or scaled alongside those two, and is exercised in
`_scanning_rig.scad`'s own `link_checks()`/`boost_checks()`/`riser_checks()`
asserts rather than left to informal proportion.

**Framing is a constraint, not a comment**: before #486, the relationship
between platter size and frame width existed only as prose in this file and
in `playbooks/scan_a_capture.md` — nothing in `_scanning_rig.scad` itself
would have failed loudly if a platter scale-up outgrew the camera's field of
view, which is exactly what a first draft of the #486 scale-up did (the
222mm platter at the pre-#486 camera geometry framed at 82%, worse than the
77% that motivated creating the setback spacer in the first place).
`_scanning_rig.scad` now declares `cam_fov_tan = 0.3803` — half the
tangent of a 4K portrait phone camera's horizontal field of view, back-solved
from the #465 measurement of the 150mm platter filling ~77% of frame at a
256mm boost-alone slant — and a `cam_frame_frac(rise, run)` function that
divides `platter_d` by twice the tangent-scaled slant. Both `boost_checks()`
and `riser_checks()` echo the result at render time. Treat ~0.60 as the
threshold: below it, the platter has margin to spare inside the frame at
every rotation angle; approaching or exceeding it (as boost + riser alone
does, at 79%, or as an under-sized setback would) risks the platter or an
overhanging object clipping the frame edge partway through a revolution. Fit
or extend the setback spacer whenever `cam_frame_frac()` reads above ~0.60.

**Phone stand profile**: `stand_profile()` draws the side view in XY with
+Y up and +X rearward (the lean direction), then `phone_stand()` extrudes it
along Z (`stand_w`, the stand's width) — so every layer of the print is the
identical cross-section and no part of the wedge/lip/backrest can overhang
regardless of `lean`. Because the profile's "up" is already +Y, the exported
STL is print-oriented (flat face on the bed) and already reads upright once
the viewers apply their Z-up→Y-up conversion (see
[OVERVIEW.md](OVERVIEW.md#viewer-rotation)) — a pattern worth reusing for
future single-profile extruded parts. The cradle floor is carried above the
foot plate by a `hull()`-based wedge (tilted floor strip to a shallow strip
sunk into the foot) rather than being sunk into the foot directly, so the
tilted floor stays supported across its full width at any `lean`. A cable
notch is cut through the lip and floor in the slot's own tipped-back frame;
its deepest point is bounded (`stand_base_t - 1 + 4*sin(lean) - 0.5*cos(lean)`)
to stay well clear of severing the foot plate across the customizer's `lean`
range.

### sink-tray/

| File | Role |
|------|------|
| `tray_foot.scad` | Renderable — cylindrical foot with counterbore for screw attachment |
| `tray_foot.parameters.json` | In-browser customizer manifest for `tray_foot` |
| `meta.json` | Project metadata (description, tags, difficulty) |
| `IMG_2843.jpg`, `IMG_2844.jpg` | Reference photos |

### square-post-shim/

| File | Role |
|------|------|
| `square_post_shim.scad` | Renderable — L-shaped corner shim |
| `square_post_shim.parameters.json` | In-browser customizer manifest for `square_post_shim` |
| `meta.json` | Project metadata (description, tags, difficulty, printing notes) |

L-shaped corner shim that takes up play between a square exercise-bike post
and its socket (issue #533). Caliper readings from the issue: socket inside
30.86mm and 31.42mm; post outside 30.80mm and 30.17mm. Pairing the loose
axes (30.80mm post in the 31.42mm socket, 30.17mm post in the 30.86mm
socket) gives gaps of 0.62mm and 0.69mm, so the default `shim_t = 0.6` is
snug on both faces at once — which is why the shim is an L rather than a
flat strip: both axes need taking up together.

The part is modelled in print orientation, Z-up, flange flat on the bed:
an L can't lie flat without a 90-degree overhang, so it prints standing
upright on its flange with the two legs as vertical walls and a tapered
lead-in at the free end. No supports are needed. Wall thickness on an
upright wall like this comes from extrusion line width rather than layer
height, so a printed part is worth checking with calipers against the
nominal `shim_t`.

Fit the shim on the post corner diagonally opposite the socket's pop-pin
knob, with the flange hooked over the top of the collar rim so it can't
slide down the tube — that corner keeps both legs clear of the pin hole
and pushes the post toward the pin side.

### toaster-lid/

| File | Role |
|------|------|
| `_toaster_lid.scad` | Shared library — toaster dimensions, fits, both halves, the nameplate (no top-level geometry) |
| `_toaster_lid_lettering.scad` | Shared library — stroke-capital glyph table and line layout used by the nameplate |
| `toaster_lid_half_a.scad` | Renderable — cable-end half, carries the two joint tongues |
| `toaster_lid_half_b.scad` | Renderable — lever-end half, carries the two joint notches |
| `toaster_lid_nameplate.scad` | Renderable — 240 mm full-width nameplate with two lines of raised capitals |
| `toaster_lid_assembly.scad` | Renderable — viewing aid and hero: both halves the right way up with the nameplate on top |
| `toaster_lid_half_a.parameters.json`, `toaster_lid_half_b.parameters.json`, `toaster_lid_nameplate.parameters.json` | In-browser customizer manifests (the assembly has none) |
| `meta.json` | Project metadata, including the heat warning and gluing steps |

Drop-on crumb cover for a long-slot toaster kept for gluten-free bread. The
dimensions come from tape-measure photos (plate about 352 x 119 mm, chrome
slot surround at most 5 mm proud, lever knob flush with the plate, a 30 mm
cable-end tab sticking out about 15 mm) and the lid cannot be test-fitted,
so every fit errs loose:

| Fit | Value | Absorbs |
|---|---|---|
| Plate length | 2.5 mm per end | plate up to 357 mm |
| Plate width | 2.5 mm per side | plate up to 124 mm |
| Inner corners | r 14, below the plate's own radius | corner radius error |
| Seating height | lid on chrome (≤ 5 mm); skirt edge 18 mm below the top's inner face | chrome 0–5 mm |
| Lever slot | 44 mm for a 35 mm knob | 4.5 mm per side |
| Cable-tab slot | 44 mm for a 30 mm tab | 7 mm per side |
| Tongue in notch | 0.8 mm per side and at the tip | first-layer spread, misalignment |
| Butt seam | 0.8 mm total | first-layer spread, glue film |
| Nameplate on lid | 2 mm inset per long edge | ±2 mm by-eye placement |

**Pose.** Both halves are modelled Z-up, top face on the bed and skirt
rising, in their glued positions, so they print as exported without
supports and `mating_pairs` checks the real joint. The end slots cut the
skirt only and are open at its free edge; the top is never cut, so the
slots stay covered. The assembly flips the halves the right way up with
`rotate([180, 0, 0])` inside a translate — a viewing pose, not a top-level
viewer rotation.

**Joint.** Half A's top plate runs 25 mm past the seam as two 8 mm tongues
beside the skirts, thickened 2 mm upward so they also glue to half B's skirt,
and drop into through-notches in half B's top. With 0.8 mm per face the
tongues only locate the halves; epoxy fills the gaps.

**Structural nameplate.** The nameplate is 240 mm long (120 mm each side of
the seam), as thick as the lid's top, and as wide as the lid less 2 mm per
long edge (`plate_tag_w` is derived from `plate_w` and `clearance`, which is
why its manifest carries those two). Glued over the seam and both tongues it
is the main tie between the halves. As a separate part its letters print
face up and no glyph is cut by the seam. Line length, not width, limits the
letter size: 13.8 mm caps for "GLUTEN-FREE ONLY." and 9 mm caps for
"VIOLATORS WILL BE TOASTED.", every stroke at least 1.6 mm.

**No `text()`, all capitals.** `scripts/test_scad_fonts.py` bans `text()`
repo-wide because the browser customizer ships no fonts, so the glyphs are
hand-built round-ended strokes in `_toaster_lid_lettering.scad`. A capital
set needs only 17 simple glyphs; an unknown character fails an assert
rather than vanishing. All glyphs are unioned in 2D and extruded once, so
the hyphen and full stops are fused to the backing.
`scripts/test_toaster_lid.py` pins the dimensions, fits and labels and runs
every manifest range corner through the library's asserts.

### toothbrush/

Multi-part toothbrush and toothpaste holder system with a solid base,
vertical backplate, dovetail-attached clips, and a removable drip tray.

| File | Role |
|------|------|
| `_toothbrush_holder.scad` | Shared library — all modules and parameters for the holder system (no top-level geometry) |
| `Toothbrush holder.scad` | Renderable — full holder assembly in native Z-up |
| `Toothbrush tray.scad` | Renderable — drip tray with alignment grooves; also `use`d by `Toothbrush assembly.scad` as a module |
| `Toothbrush assembly.scad` | Renderable — assembly preview (holder + tray) |
| `Toothbrush backplate.scad` | Renderable — backplate with dovetail rails; the sole file in the repo keeping a top-level `rotate([-90, 0, 0])`, and it is a *print* orientation: `toothbrush_backplate()` stands upright in the library and this lays it on its back, flat on the bed (allowlisted in `scripts/test_scad_orientation.py`) |
| `Toothbrush clip test.scad` | Renderable — single brush clip, oriented for test printing |
| `Toothpaste clip.scad` | Renderable — single paste clip, oriented for test printing |
| `Toothpaste hanger.scad` | Renderable — cap-up paste hanger (backing block + two-prong cap-neck fork), oriented for test printing; mounts on the same rail as `Toothpaste clip.scad` |
| `Toothpaste hanger.parameters.json` | In-browser customizer manifest for `Toothpaste hanger` |
| `meta.json` | Project metadata (description, tags, difficulty) |
| `dependency-graph.md` | Auto-generated `include`/`use` dependency graph |

**File naming**: don't suffix a new test-print-oriented renderable's filename
with "test" — name it after the part it contains. `Toothpaste clip.scad` and
`Toothpaste hanger.scad` were both renamed off of a "... test.scad" pattern
after PR #480 review flagged it: "Why is it 'toothpaste hanger _test_'? ...
The 'test' bits are superfluous." `Toothbrush clip test.scad` predates that
feedback and was left as-is — don't treat it as precedent for a new name.

**Key parameters**: `Toothbrush tray.scad` carries two `head_peg()` posts and
two `support_spike()` posts (module names changed in issue #388;
`head_spike()` no longer exists). The head pegs are an 8 mm shaft
(`head_peg_d`), 30 mm tall total (`head_peg_height`), tapering over the top
10 mm (`head_peg_taper`) to a flat 6 mm-diameter tip (`head_peg_tip_d`, a
3 mm radius per PR #389 review, not a sharp point), with a 1.5 mm flare at
the base (`head_peg_flare`); they park a detached brush head upright while
it dries (issue #371) and sit at tray-local `(±head_peg_x, head_peg_y)` = `(±36,
26)`, the tray's front inner corners, inset by `head_r` (11 mm, the parked
head's own base radius — the controlling clearance, larger than the peg's
own flare radius) plus `head_peg_gap` (1 mm) so the parked head clears the
corner fillet and side walls. They were moved there in issue #388 so a
parked head can't clash with the brushes hanging in the clips. The two `support_spike()` posts keep the
unchanged 4 mm → 3 mm domed profile but are now 30 mm tall (`spike_height`,
10 mm taller, issue #388), still at `x = ±brush_spike_spacing/2` (=
`±grip_spacing/2`, exactly under the clip axes, the same X as the alignment
grooves) and `y = brush_spike_y` (−6.2 mm), acting as standoffs so a parked
toothbrush rests on a point rather than in standing water (issue #374). The
clip bore axis is at tray-local `y = −3.5`; `brush_spike_y` is pulled 2.7 mm
behind it so the flared base clears the groove footprint (`y ∈ [−2.2, 2.2]`)
— no post ever stands on the ~1.5 mm of floor above a groove. The tray is
100 × 65 × 10 mm and grows forward only (issue #377): the base and its
alignment pegs are already printed, so `base_depth` (55 mm) and `peg_y`
(30 mm) are unchanged and `tray_shift_y` (7.5 mm) offsets the shell from the
tray's local origin, which stays on the peg line. The grooves and `Toothbrush
assembly.scad`'s placement are therefore unaffected, at the cost of the
tray's front 15 mm overhanging the base's front edge. The cap-up toothpaste
hanger (`paste_hanger_piece()`, issue #476) defaults `cap_neck_d` to 27.4 mm
and `cap_flange_d` to 33.7 mm, the caliper-measured narrowest and widest
sections of the cap (issue #484), plus `prong_t` at 4 mm — all three exposed
in the customizer. `fork_z_axis` is derived from `fork_web + neck_slot_w / 2`
rather than hard-coded, so the cap's flange always clears the arm face
regardless of the `cap_neck_d` the customizer is set to. `mouth_flare` is
likewise derived, as `max(0, min(3, (cap_flange_d - neck_slot_w)/2 -
flange_bearing))`, so the insertion funnel can never open wider than the
flange — a fixed flare would otherwise let the cap drop straight through
instead of being guided into the slot. The `scans/toothpaste` reference mesh
is deliberately not imported —
it is a convex hull contaminated with platter geometry out to the capture's
85 mm crop radius, so it cannot supply the cap's neck waist (a concavity a
hull can't carry) and would only be usable as clearance geometry, not as a
`difference()` operand for the fork.

**Rejected: reworking the clips themselves to grip the brush.** Issue #371
also asked for a fix to the clips sliding brushes to the ground, and PR #373
initially added a `brush_rest_shelf()` module — a C-shaped shelf across the
bottom of each clip's bore with a drain hole — as a way to make the clip
itself hold the brush. The owner rejected this mid-PR and had it reverted:
"Keep the spikes on the tray but revert the changes to the toothbrush grips.
That approach won't work." There is no `brush_rest_shelf` module in the repo
today. The standing fix for "toothbrush falls out of / slides down the
clips" is standoff spikes on the tray floor (above), not a modification to
`c_clip()` or `brush_clip_piece()` — don't re-propose clip-side gripping
geometry on the strength of #371 alone.

See [OVERVIEW.md](OVERVIEW.md#dovetail-joint-system-toothbrush) for the
dovetail joint system used between the backplate and clips.

### ukulele-wall-hook/

Single-piece wall-mounted yoke that cradles a ukulele neck behind the
headstock. A rounded mounting plate (50×70×8mm, two counterbored screw holes
for #8/4-5mm wall screws) carries two capsule-section prongs that project
forward and curl upward, forming an upward-opening cradle. Authored
plate-upright (plate tall in +Z, prongs projecting in +Y) — an "upright"
model like `hex-connector`/`sink-tray`.

| File | Role |
|------|------|
| `ukulele_hook.scad` | Renderable — single file, no library split, no inter-file dependencies (no `dependency-graph.md`, same as `sink-tray`) |
| `ukulele_hook.parameters.json` | In-browser customizer manifest (`plate_w`, `plate_h`, `prong_len`, `screw_spacing`, `root_r`) |
| `meta.json` | Project metadata (description, tags: household/organizer/wall-mount, difficulty: beginner, hardware BOM: 2 wall screws, `printing_notes`) |

**Key parameters**: `tip_gap` (56mm, center-to-center of prong tips) sets the
neck-cradle clear width (`tip_gap - 2*prong_r` = 42mm). A ukulele neck narrows
to ~36mm at the nut (confirmed via PR #294 review comment), so `tip_gap` is
kept several mm above that so the neck drops in without binding. The prong
root is flared (`root_r = 9.5` tapering to `prong_r = 7` over `flare_len = 20`
mm along the prong axis) because a constant-radius capsule met the plate in a
sharp corner and one arm snapped there (issue #390); `prong_root_y` is
derived as `root_r + 0.5` so the root sphere's back pole never crosses the
Y=0 wall face at any customizer value; `root_r` above 10 pushes the root past
the plate outline at the default `plate_w = 50`; and screw holes are
differenced from the whole part so a flare can never fill a counterbore.

### vacuum-hose/

Vacuum hose fittings for workshop dust collection. Two models share this
directory: an adapter and a reducer.

| File | Role |
|------|------|
| `adapter.scad` | Renderable — male-to-male adapter joining 50mm OD hose to 35mm OD hose; 2mm tip taper over 10mm aids insertion |
| `reducer.scad` | Renderable — reducer connecting 49mm OD hose to 30mm ID hose; tapered ends for snug fit |
| `adapter.parameters.json` | In-browser customizer manifest for `adapter` |
| `reducer.parameters.json` | In-browser customizer manifest for `reducer` |
| `meta.json` | Project metadata (description, tags, difficulty, version) |

Both files share the same helper/module structure: `disc(d, h=0.01)` (thin
cylinder used as hull anchor), `taper_segment(d1, d2, z1, z2)` (hull of two
discs at different Z-heights), `outer_shell()` and `inner_bore()` (each a union
of taper segments). The assembly uses `difference() { outer_shell(); translate([0, 0, -0.1]) inner_bore(); }` — the `-0.1` extends the bore past the near face and the far-end inner bore adds `+0.1` beyond the last breakpoint, ensuring clean boolean cuts at both end faces (standard OpenSCAD technique to avoid Z-fighting at coplanar faces).
