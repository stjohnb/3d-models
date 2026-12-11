# 3D Models — Developer Overview

## Doc map

| Doc | Read this when | Depth |
|---|---|---|
| [PRODUCT.md](PRODUCT.md) | Deciding what the product must do and why | **Entry point** |
| [OVERVIEW.md](OVERVIEW.md) (this doc) | Starting technical work in this repo | **Entry point** |
| [model-projects.md](model-projects.md) | Adding or editing a model, need per-project file tables, geometry, or parameters | **Reference** |
| [web-viewer.md](web-viewer.md) | Working on `index.html`, `embed.html`, standalone viewers, or OEmbed | **Reference** |
| [ci-pipeline.md](ci-pipeline.md) | Touching `build.yml` or any CI/build step | **Reference** |
| [OPENSCAD_LIBRARIES.md](OPENSCAD_LIBRARIES.md) | Proposing new model geometry; check before reimplementing a common pattern | **Reference** |
| [claws-automation.md](claws-automation.md) | Understanding how Claws manages this repo's issues, PRs, and labels | **Reference** |
| [agent-notes.md](agent-notes.md) | Need a durable operator/CI/automation gotcha not tied to one subsystem | **Reference** |
| [observability.md](observability.md) | Checking what this repo logs, which analytics it emits, and where alerts come from | **Reference** |
| [security.md](security.md) | Adding a secret, dependency, action or publish target | **Reference** |
| [DESIGN.md](DESIGN.md) | Changing `index.html`'s visual design — palette tokens, display face, motion | **Deep dive** |
| [public-snapshot.md](public-snapshot.md) | Working on the public-mirror sync (`sync_public_snapshot.py`) | **Deep dive** |
| [website-checklist-audit.md](website-checklist-audit.md) | Checking spec-compliance status against the specification.website checklist | **Deep dive** |
| [blog-post.md](blog-post.md) | Editing the personal blog draft | **Deep dive** |

## Purpose

A collection of 3D-printable models designed in OpenSCAD. A CI pipeline
automatically renders `.scad` source files into downloadable `.stl` files,
generates PNG thumbnails, validates mesh integrity, and deploys an interactive
Three.js viewer to [bstjohn.net/3d-models](https://www.bstjohn.net/3d-models/).

## Repository Structure

```
├── adjustable-bracket/   # Two-piece adjustable bracket with bolt slot
├── bench-dog-blank/      # Flush plug for countersunk 18mm bench dog holes, with a pliers-grippable recess for removal
├── bin-foot-opener/      # Toe-operated pull that screws to the inside of a pull-out bin drawer front
├── blast-gate/           # Inline sliding blast gate for 51mm PVC vacuum lines
├── busy-board-enclosure/  # Front plate (v3: clear polycarbonate, DXF; v2: opaque printed), black frame, back tray and screwed battery door for the busy board PCB v2.0 and v3.0
├── climbing-frame/       # 1:20 scale model of the planned garden climbing frame: frame with deck, ladder and climbing wall, slide, swing, rope net, plus a viewing-aid assembly; cube-ended and A-frame swing-end versions
├── component-storage-box/ # Single-piece 250 x 250 x 70 mm electronics organiser filling an A1 plate: 5 x 5 grid of 50 mm cells in ten compartments
├── desk-armrest/         # Clip-on standing-desk elbow rest: slides over a 19.37 mm tabletop edge, 70 mm lower jaw, 130 mm arm; printed on its side
├── drawer-organiser/     # Gridfinity-compatible drawer organiser: interlocking baseplate tiles, bins, and full-drawer container layout
├── esp32-display-case/   # Two-part snap-fit case for the ESP32-2432S028R display board, w/ stylus holder
├── ha-carlink-enclosure/  # Two-part under-dash enclosure for the ha-carlink carrier PCB v0.1, cell trough + strain relief + clamp-boss fixing
├── heating-controller-box/  # Two-part wall enclosure for the CYD heating controller; the faceplate carries the 97 x 100 mm carrier PCB
├── hex-connector/        # Single-piece hexagonal male-female connector
├── home-model/           # 1:100 massing model of the house, plot tiles and garden room from the architect's drawings
├── jigsaw-peg/           # Replacement peg for a missing jigsaw piece peg, 3.8mm x 6mm hole
├── long-drawer-organiser/  # 10 x 10 organiser for a second, long-implement drawer; includes drawer-organiser's geometry library across projects
├── macbook-pro-laptop-stand/  # Parametric vertical laptop dock with swept arch frame
├── muesli-dispenser/     # Rotary drum dispenser that bolts through a cereal box's side wall; first food-contact model
├── nz-ski-fields/        # Topographic terrain model of the NZ ski-fields region (3-part split)
├── pi-rack-shelf/        # 2U 19" rack shelf for four cased Raspberry Pis standing on their long edge, split into two bolted A1-bed halves
├── power-workshop/       # Fisher-Price Power Workshop replacement parts
├── resistor-storage-box/  # Open-top bag-file box for resistor kit bags, end-wall thumb scoops, push-on lid
├── rf433-bridge-enclosure/  # Two-part enclosure for the RF433 bridge carrier board: USB window, open SMA-jack slot, clamp-boss fixing, optional floor screw holes
├── scanning-rig/         # Photogrammetry rig: hand-rotated turntable + generic leaning phone stand + keyed connecting link with a low rail + camera setback/boost plinth (the stand's only mount) + optional height/angle riser + optional further-setback spacer
├── sink-tray/            # Sink tray foot
├── square-post-shim/     # L-shaped corner shim for a square exercise-bike post/socket fit
├── toothbrush/           # Toothbrush/toothpaste holder system
├── ukulele-wall-hook/    # Single-piece wall-mounted yoke that cradles a ukulele neck
├── vacuum-hose/          # Vacuum hose fittings (adapter and reducer)
├── pages/                # Project spec pages (static HTML, inline SVG): design records published privately by pages.yml
│   ├── index.html            # Lists every project spec page
│   └── climbing-frame/       # Climbing-frame geometry, drawings, checks, sourcing, costings and issue history
│       ├── index.html            # The published page (self-contained; figures spliced from src/*.svg)
│       ├── notes.md              # Working notes on timber and materials (repo only, not published)
│       └── src/                  # Node figure generators (diagrams.js, aframe_diagram.js), their committed SVGs, and the calculation scripts behind the tables (repo only)
├── ideas/                # Feature ideas, rejected patterns, and cross-project learnings
├── scans/                # Watertight reference meshes of scanned real-world objects, as design input; the only committed STLs (see `scans/README.md`)
├── scripts/
│   ├── scad-dep-graph.sh       # Generates per-project Mermaid dependency graphs
│   ├── capped-openscad.sh      # Wraps openscad in a memory + wall-clock cap (CI render steps; issue #272)
│   ├── test_capped_openscad.py # Tests for capped-openscad.sh (mem/timeout cap behavior, exit code propagation)
│   ├── generate-standalone.py  # Generates self-contained single-file HTML viewers
│   ├── generate-gallery.py     # Generates README model gallery from models.json
│   ├── oembed_helpers.py       # Shared Python helpers (slugify, parse_scad_map, load_meta_failures, etc.)
│   ├── validate_stl_meshes.py  # ADMesh audit for rendered STLs: mesh integrity, volume, bounds, bed-contact hint, print-time estimate
│   ├── check_interference.py   # Geometric overlap detection for mating part pairs (meta.json mating_pairs)
│   ├── fetch_openscad_wasm.py  # Fetches pinned openscad-wasm release into $HOME/.cache/3d-models/openscad-wasm/<version>/ and stages to site/openscad/
│   ├── threejs_assets.py       # Single source of truth for the pinned Three.js version and SHA-256 asset hashes
│   ├── fetch_threejs.py        # Fetches the pinned Three.js release into $HOME/.cache/3d-models/threejs/ and stages it same-origin to site/vendor/three/<version>/ with hash verification (issue #403)
│   ├── faro_assets.py          # Pinned Grafana Faro RUM version, SHA-256 and bundled-package versions
│   ├── fetch_faro.py           # Fetches the pinned Faro IIFE bundle into $HOME/.cache/3d-models/faro/ and stages it same-origin to site/vendor/faro/<version>/ with hash verification
│   ├── asset_cache.py          # Host-level download-cache root shared by threejs_assets and fetch_openscad_wasm (issue #460)
│   ├── fetch_terrain_heightmap.py  # One-off generator: fetch a lat/lon terrain heightmap PNG (Mapzen terrarium tiles via AWS Open Data); not used by CI
│   ├── generate_lake_bed.py        # One-off generator: bake lakebed bathymetry PNG from heightmap for nz-ski-fields; not used by CI
│   ├── render_view.py          # Render an arbitrary OpenSCAD view to PNG via capped-openscad.sh (developer/agent tool, not used by CI)
│   ├── request-issue-preview.sh  # Pushes candidate geometry, manifests and model tests to claws/preview-issue-<id> so CI renders it to issue-preview/<id>/<sha8>/ without a PR; Claws retires the branch on Refined/close; `--cleanup` is the manual fallback; see playbooks/preview_a_proposed_model.md
│   ├── preview_summary.py      # CI: writes an issue preview's preview-summary.json (thumbnails, sizes, triangles, validation, interference, markdown)
│   ├── pr_preview_comment.py   # CI: posts/updates the PR "🔍 Model Preview" comment via the Forgejo issues API, reusing preview_summary.py
│   ├── spec_pages.py           # Checks pages/ figures: generator output == committed SVG == page's inline SVG; `--write` re-splices
│   ├── pages_pr_comment.py     # CI (pages.yml): posts/updates the PR "📄 Spec pages" comment linking the private pages build
│   ├── test_spec_pages.py      # Fails when a committed SVG drifts from its generator or the page; pages load no external assets
│   ├── test_pages_pr_comment.py  # Hermetic tests for pages_pr_comment.py
│   ├── test_pages_workflow.py  # Text-level invariant checks on pages.yml and the spec-pages cleanup step
│   ├── scan_pipeline.py        # Photogrammetry CLI: scanning-rig capture video or folder of stills → scaled STL (operator tool, not used by CI)
│   ├── scan_frames.py          # Frame extraction (ffmpeg) from a capture video or folder of stills, sharpness-binned and hold-aware frame selection for scan_pipeline
│   ├── scan_masks.py           # Platter-ellipse + salient-object masking for scan_pipeline (COLMAP mask PNGs); mask-geometry tests skip unless `cv2` is importable (`nix develop .#scan`)
│   ├── scan_colmap.py          # COLMAP/OpenMVS command lines for scan_pipeline (CPU-only: never patch_match_stereo); its test also validates option names against a real colmap when one is on PATH
│   ├── scan_mesh.py            # Platter-plane fit, mm scaling, cropping and STL export for scan_pipeline
│   ├── scan_reference.py       # Watertight, size-budgeted reference meshes from a cleaned scan (convex hull / axis-aware slab-hull union) for scan_pipeline
│   ├── external_assets.py      # Files a project's .scad files reference from outside the project dir, and the customizer's staging rule (CI's source-zip, parameter-manifest and source-staging steps)
│   ├── render_cache.py         # Content-addressed render cache key computation (used by CI render step)
│   ├── project_dates.py        # Per-project last-commit dates (models.json `updated`; landing-page recency ordering)
│   ├── test_wasm_customizer.mjs  # Node.js integration test for the in-browser WASM customizer pipeline
│   ├── test_hash_routing.mjs    # Node.js test for index.html's parseHash/formatHash URL grammar
│   ├── test_hash_history.mjs    # Node.js test for index.html's hashWriteMode push/replace/skip decision
│   ├── test_landing_order.mjs   # Node.js test for index.html's landing-gallery project ranking
│   ├── test_viewer_invariants.py # Text-level checks on index.html/embed.html (build markers, slugify/PUBLIC_REPO parity, innerHTML)
│   ├── test_build_workflow.py  # Text-level invariant checks on build.yml/flake.nix (ImageMagick font args, no-toolchain-setup-actions, no-Xvfb, EGL pinning); see ci-pipeline.md
│   ├── sync_public_snapshot.py  # Builds a sanitized public snapshot for stjohnb/3d-models; not used by CI
│   ├── test_sync_public_snapshot.py  # Tests for sync_public_snapshot; runs in CI's unit-test step
│   ├── image_metadata.py       # Finds/strips embedded EXIF/XMP/IPTC/comment metadata from tracked images (issue #536)
│   └── test_image_metadata.py  # Pins every tracked image clean of metadata
├── README.md             # Project readme; gallery section auto-generated (see below)
├── README.public.md      # Hand-maintained readme; staged as README.md in the public snapshot (stjohnb/3d-models)
├── filament-colors.json  # Shared color palette (single source of truth)
├── .openscad-version     # Committed expected OpenSCAD version baseline; CI warns on drift; bumped with the nixpkgs-openscad rev
├── flake.nix             # Repo-owned CI/dev toolchain (default/pages/scan devShells); OpenSCAD from the commit-pinned nixpkgs-openscad input; see ci-pipeline.md
├── flake.lock            # Locked nixpkgs (lock maintenance moves it) and nixpkgs-openscad (fixed rev) consumed by flake.nix
├── index.html            # Single-page 3D viewer: tree browser + 1–3 model panes (deployed to S3)
├── embed.html            # Minimal single-model viewer for iframe/OEmbed embedding
├── openscad-worker.js    # Web Worker — runs openscad-wasm renders off the main thread
├── favicon.svg           # SVG site favicon — dark background cube glyph; deployed to site/
├── site.webmanifest      # Web app manifest (PWA metadata: name, theme, icons); deployed to site/
├── robots.txt            # Served at /3d-models/robots.txt (authoritative crawlers copy needs origin-root infra)
├── llms.txt              # AI agent discoverability file; served at /3d-models/llms.txt
├── meta.schema.json      # JSON Schema for per-project meta.json files
├── parameters.schema.json  # JSON Schema for per-model parameter manifests (<basename>.parameters.json)
├── AGENTS.md             # Canonical root agent instructions: repo summary, read-first docs, and key invariants
├── claws.json            # Opts this repo into Claws automation (`{"enabled": true}`); per-job disables live here in `disabledJobs` (unioned with the automation host's config); `issuePreviewSummaryUrl` tells Claws where PR-less preview summaries deploy; `avatar` points at `docs/avatar.svg` — see claws-automation.md
├── .agents/
│   ├── issue-refiner.md      # Subagent: refines GitHub issues into implementation plans
│   ├── issue-implementer.md  # Subagent: implements approved plans while preserving CI invariants
│   └── pr-reviewer.md        # Subagent: reviews PR diffs against CI-enforced invariants
├── playbooks/
│   ├── iterate_with_render_view.md  # How to use render_view.py for iterative local design
│   ├── scan_a_capture.md            # How to run the photogrammetry pipeline on a scanning-rig capture video or folder of stills
│   └── preview_a_proposed_model.md  # How to request a PR-less CI render preview during issue planning
├── .forgejo/
│   └── workflows/            # Forgejo Actions (the forge is git.home.bstjohn.net)
│       ├── browser-asset-scan.yml  # CI: check the pinned Three.js version against OSV (PRs, main, weekly)
│       ├── build.yml             # CI: render, validate, thumbnail, deploy
│       ├── pages.yml             # CI: publish pages/ to the private pages host (docs/main and pr/pr-{N})
│       ├── pr-preview-cleanup.yml  # CI: delete pr-preview/pr-{N}/ and the spec pages' pr/pr-{N}/ on PR close, and issue-preview/{id}/ on preview-branch delete
│       └── render-heavy.yml      # CI: on-demand ram-12g render of heavy models build.yml deferred, into the S3 render cache
├── .github/
│   └── actions/
│       └── setup-nix/
│           └── action.yml    # Composite action Forgejo resolves by path: puts `nix` on PATH or fails fast
└── docs/
    ├── OVERVIEW.md             # This file — main entry point
    ├── model-projects.md       # Per-project file tables, geometry, and key parameters
    ├── web-viewer.md           # Detailed index.html/embed.html/standalone/OEmbed reference
    ├── avatar.svg              # Repo avatar shown by the Claws dashboard (claws.json "avatar"); not deployed to the site
    ├── DESIGN.md               # Visual design choices for index.html (palette tokens, display face, motion)
    ├── ci-pipeline.md          # Detailed CI/CD pipeline step-by-step documentation
    ├── OPENSCAD_LIBRARIES.md   # Catalogue of available third-party OpenSCAD libraries
    ├── claws-automation.md     # How the Claws automation service manages issues, PRs, and docs (auto-maintained)
    ├── PRODUCT.md              # Product intent and requirements index
    ├── product/                # Focused product-requirement areas (indexed by PRODUCT.md)
    ├── agent-notes.md          # Durable operator/automation gotchas verified from current repo behavior
    ├── blog-post.md            # Draft blog post about the project
    ├── website-checklist-audit.md  # specification.website checklist audit
    └── public-snapshot.md      # Policy and usage guide for sync_public_snapshot.py
```

Each model project has its own top-level directory containing `.scad` source
files and a `meta.json` metadata file. STL outputs are gitignored — they are
generated artifacts produced by CI.

Python script tests are auto-discovered by `python3 -m pytest scripts/`.

## Model Projects

| Project | Summary |
|---|---|
| `adjustable-bracket/` | Two interlocking pieces (M5 bolt through adjustment slot), span ~125–155mm |
| `bench-dog-blank/` | Flush plug for countersunk 18mm bench dog holes in 18mm plywood, with a recessed pliers-grip bar in the top face for removal |
| `bin-foot-opener/` | Toe-operated pull that screws to the inside face of a pull-out bin drawer front |
| `blast-gate/` | Sliding blast gate for 51mm OD PVC vacuum lines; related to `vacuum-hose` |
| `busy-board-enclosure/` | Housing for the child's busy board PCB v3.0 by default (210 x 222 mm board, 235.6 x 247.6 mm outside) or v2.0 with `board_v3 = false` (222 mm square, 247.6 mm square outside). v3's front is a 3 mm clear polycarbonate plate, cut from the `busy_board_plate.dxf` the build exports; v2's is an opaque printed 5 mm plate with ribs, 3 mm control seats, captive holes its 5 mm LEDs poke through from printed carriers, closed-skin bar-graph windows and a display pane screwed in from behind (plus a test coupon, the pane retainer and four LED carrier parts). Either plate carries five arcade buttons (v2: six), three pots, an encoder, three toggles, a slide switch and a small-hole buzzer grille, held in a black printed frame whose lip covers its edge; the board on standoffs from the tray, 15 mm behind the plate, with the controls through its cut-outs; back tray with a screwed compartment for the three-cell LiFePO4 pack, a PCM pocket and the CR-TL24 charger behind a recessed USB-C pocket in the left wall; no fixing or solder joint reachable from the play side |
| `climbing-frame/` | 1:20 printable scale model of the planned garden climbing frame: frame with deck, ladder and climbing wall, slide, swing (printed twice), rope net, plus a viewing-aid assembly, each frame, net and assembly in a cube-ended and an A-frame swing-end version |
| `component-storage-box/` | Single-piece open-top electronics component organiser filling a Bambu Lab A1 plate: 250 x 250 x 70 mm, a 5 x 5 grid of 50 mm cells tiled into ten compartments (two 1x1, the rest 2x1, 3x1, one 3x2) |
| `desk-armrest/` | Clip-on standing-desk elbow rest that slides over a 19.37 mm tabletop edge: top plate, 70 mm lower jaw, 130 mm tapered arm; one profile extruded to 90 mm wide, printed on its side |
| `drawer-organiser/` | Gridfinity-compatible drawer organiser: a 15×10 grid of interlocking 5×5 baseplate tiles covering a 630×424×69mm drawer, plus storage bins, a full-drawer assembly preview, and downloadable bed-splittable container parts |
| `esp32-display-case/` | Two-part snap-fit case for the ESP32-2432S028R ("Cheap Yellow Display") board, with an integrated snap-in stylus holder |
| `heating-controller-box/` | Two-part printed wall enclosure for the ESP32-2432S028R heating and hot-water controller: faceplate carrying the framed display, Hand-Off-Auto toggles, indicator lamps and the 97 x 100 mm carrier PCB on insert posts, so it is wired on the bench; base a wall shell with a wiring channel, cable-tie anchors and a stylus sleeve; heat-set inserts throughout |
| `hex-connector/` | Single-piece hex male/female connector, 30mm tall, loose press fit |
| `home-model/` | 1:100 printable massing model of the owner's house, plot tiles and garden room from the architect's drawings: four parts (house, garden room, two site tiles) plus a viewing-aid assembly |
| `jigsaw-peg/` | Replacement peg for a missing jigsaw peg: 5.8mm head standing 7.4mm proud, 3.6mm shank sized for a 3.8mm x 6mm hole |
| `long-drawer-organiser/` | Organiser for a 422×425×69mm long-implement drawer: a 10×10 floor of drawer-organiser's 5×5 tiles, a flared 2×10 and an unflared 4×10 container in columns 1–6, two 2×8 slots (each the printed 2×5 half plus a 2×3 back piece), a three-sided 4×1 across their front and a 4×1 open on one short side behind them; shares `drawer-organiser/_drawer_organiser.scad` by cross-project include |
| `macbook-pro-laptop-stand/` | Vertical laptop dock with swept arch ribbons; single-slot and dual-slot (two laptops side by side) variants |
| `muesli-dispenser/` | Rotary drum dispenser that bolts through a ~200 x 300 x 200 mm cereal box's side wall; turn the external knob to dispense through a chute, no reaching inside; first food-contact model |
| `nz-ski-fields/` | Topographic NZ terrain model split into three separately-printable parts (lake/terrain/snow); viewer shows them as a coloured composite assembly |
| `power-workshop/` | Fisher-Price Power Workshop replacement parts sharing a square-peg connection |
| `scanning-rig/` | Fully-printed photogrammetry rig: hand-rotated turntable (V-groove race + centring spindle, no bearings), a generic leaning phone stand (default fits an iPhone 15 Pro, bare or cased), a `rig_link` connecting the two so hand-turning can neither slide the base out from under the fixed masking ellipse nor twist it inside the collar (two keys in the collar bore lock into notches in the base rim), a `scan_boost` plinth standing behind the link's low rail that carries the rig's only stand pocket, an optional `scan_riser` that drops into the boost's own pocket and re-presents an identical one higher up to correct the camera's elevation over the platter without changing the boost, and an optional `scan_setback` spacer that inserts between the link and the boost for another 50mm of setback when the platter still fills the frame |
| `sink-tray/` | Single-file sink tray foot with counterbore |
| `square-post-shim/` | L-shaped corner shim that wraps one corner of a square exercise-bike post and shims two adjacent faces at once, with a flange that hooks over the socket collar rim |
| `toothbrush/` | Multi-part holder system with dovetail-attached clips and a removable drip tray |
| `ukulele-wall-hook/` | Single-piece wall-mounted yoke with two upturned prongs that cradle a ukulele neck behind the headstock |
| `vacuum-hose/` | Adapter and reducer fittings for workshop dust collection hose |

Full per-project file tables, geometry conventions, coordinate systems, and
key parameters live in [model-projects.md](model-projects.md).

## Key Patterns

### Library vs. Renderable Files

There are two kinds of `.scad` files:

- **Library files** define shared parameters and modules but produce no
  top-level geometry. They are included by other files via `include <file.scad>`.
  CI skips these during STL rendering using three detection methods:
  underscore-prefixed filenames (`_*.scad`) are skipped by convention,
  OpenSCAD's "top level object is empty" log output catches the rest, and a
  fallback heuristic handles edge cases where the output STL is empty.

- **Renderable files** either contain top-level geometry directly or
  `include`/`use` a library and call a specific module. Each renderable file
  produces one `.stl`.

### Shared Libraries Across Projects

Gallery grouping follows directories, so a model that should appear as its
own project but reuses another project's geometry gets its own directory and
includes the other project's underscore library by relative path, e.g.
`long-drawer-organiser/_drawer_long.scad` has
`include <../drawer-organiser/_drawer_organiser.scad>`. Never copy the
library. The build follows the include chain rather than the directory:
the render cache hashes every file in it, the source zip adds the
out-of-project files (`scripts/external_assets.py <dir>`), the customizer
staging copies them to `site/sources/<their own project>/` and lists them in
the including project's `manifest.json` as `../<project>/<file>`
(`external_assets.py --stage`), and the dependency graph draws them as
`ext_` nodes. A change to the shared library re-renders every project that
includes it.

### External Libraries

The repository currently uses **no third-party OpenSCAD libraries** — every
`.scad` is self-contained. A curated catalogue of available libraries (from
openscad.org) lives in [OPENSCAD_LIBRARIES.md](OPENSCAD_LIBRARIES.md). When
planning a new model, scan that list before re-implementing common patterns
(rounded corners, threads, hinged enclosures, fastener specs).

### Dependency Graph

A visual map of `include` / `use` relationships between `.scad` files is
maintained in each project's `dependency-graph.md` (e.g.,
`power-workshop/dependency-graph.md`). These are generated by
`scripts/scad-dep-graph.sh` and CI verifies they stay current. Projects
with no inter-file dependencies do not get a graph. Library nodes use
stadium-shaped Mermaid nodes to visually distinguish them from renderable
files.

### Project Metadata (`meta.json`)

Each project directory contains a `meta.json` file validated against
`meta.schema.json` (JSON Schema draft 2020-12). The `description` field is
required; all other fields are optional. CI validates all `meta.json` files
at the start of the pipeline using the **deferred enforcement** pattern —
failures are recorded but don't block the build until the final enforcement
step. Invalid `meta.json` files are tracked in `.meta-failures` and excluded
from downstream consumption (models.json, structured data).

| Field | Type | Description |
|-------|------|-------------|
| `description` | `string` (required) | Human-readable project description |
| `tags` | `array` of `string` | Categories for filtering (e.g., `"toy-parts"`, `"organizer"`) |
| `version` | `string` (semver) | Version string (`^\d+\.\d+\.\d+$`) |
| `license` | `string` | SPDX identifier override (repo default implied when absent) |
| `difficulty` | `enum` | `"beginner"`, `"intermediate"`, or `"advanced"` |
| `hardware` | `array` of `{item, quantity, notes?}` | Bill of materials for non-printed parts |
| `printing_notes` | `array` of `string` | Free-text printer/slicer guidance; surfaced in the viewer, embed, and standalone pages. Deliberately free-text, not structured fields — issue #301 proposed a structured shape and backed off it, citing `ideas/rejected.md`'s prior decline of a "print orientation indicator". Don't re-propose structured printing metadata on the strength of this field alone |
| `relatedModels` | `array` of `string` | Directory names of related projects |
| `mating_pairs` | `array` of 2-element `string` arrays | Pairs of STL filenames that must fit without geometric overlap (validated by `check_interference.py`) |
| `complex_interior` | `boolean` | When `true`, CI renders three extra orthographic views (`_top`, `_bottom`, `_front`) to expose internal cavity geometry; used by `power-workshop` and `drawer-organiser` |
| `hero` | `string` | Rendered STL basename featured as the project's landing-gallery and README thumbnail; defaults to the first STL alphabetically. Set it explicitly on a new multi-model project when there's an obvious representative part, rather than relying on alphabetical luck — standing direction after `scanning-rig`'s thumbnail picked the wrong STL (#372). Deliberately absent for single-model projects and co-equal-parts projects (`adjustable-bracket`, `vacuum-hose`) |
| `assembly` | `object` `{stl, parts}` | Declares that one project STL's viewer card is a coloured multi-part composite rather than a single mesh — see "Composite Multi-Colour Assembly Previews" below; currently only `nz-ski-fields` uses this; `stl` values are basename-pinned (`^[A-Za-z0-9._ -]+\.stl$`) |
| `render_memory_gb` | `object` `{<basename>: GB}` | Peak memory a renderable's full STL render needs (basename without `.scad`, value ≥ 1). CI defers a marked cache miss that exceeds the runner's `RUNNER_JOB_MEMORY_GB` to `render-heavy.yml` on a `ram-12g` runner, and validation fails any mark above that tier; see [ci-pipeline.md](ci-pipeline.md), "Heavy renders". Build-only: not propagated to `models.json`; currently only `nz-ski-fields` |

Metadata is merged into `models.json` at build time. Only viewer-relevant
fields are propagated (`description`, `tags`, `difficulty`, `version`,
`hardware`, `hero`, `assembly`, `printing_notes`). `license`, `relatedModels`, and
`mating_pairs` and `render_memory_gb` are intentionally excluded from the manifest. **Directory
structure, not metadata, drives UI grouping** — a `group` field was proposed
and rejected once moving files into one directory already produced the
grouping (#196); don't add a metadata field to solve a grouping problem a
directory move already solves.

Two further fields are CI-derived, not hand-maintained in `meta.json`:
`rendered_with` (the OpenSCAD version that produced that CI run's STLs, from
`.openscad-version`/the runner's `openscad --version`, for diagnosing a fit
issue as a source change vs. a renderer regression) and `updated` (the
project directory's last-commit date from `scripts/project_dates.py`, which
needs `build.yml`'s `fetch-depth: 0` checkout — a shallow clone silently
omits it and the landing gallery falls back to interest-only ordering; see
[web-viewer.md](web-viewer.md#landing-gallery)).

### Shared Connection Pattern (power-workshop)

All `power-workshop` attachments share a square-peg connection defined once
in `_connection.scad` (male shaft + collar, female socket + snap ridge) and
composed on top by each attachment file. Beveled-transition conventions
(`hull()` between thin extrusions) and the `drill_socket.scad` parameter
overrides are documented in [model-projects.md](model-projects.md#power-workshop).

### Multi-Part Assembly Pattern (toothbrush, adjustable-bracket)

Complex models split into:
1. A **shared library** with all parameters and modules
2. **Individual render files** that `include`/`use` the library and call one module
3. **Test print files** that orient parts for printing (e.g., dovetail face down)
4. **Assembly files** that combine parts for preview in the viewer

### Composite Multi-Colour Assembly Previews (nz-ski-fields)

STL export is monochrome, so a merged assembly mesh can't show its parts in
different colours the way an OpenSCAD `color()` preview can. A project can
instead declare an `assembly` object in `meta.json` (`{stl, parts: [{stl,
color}, ...]}`) that tells every viewer to load a set of already-co-registered
part STLs — each in its own fixed colour — into one scene. `nz-ski-fields` is
the only current user (`lake.stl`/`terrain.stl`/`snow.stl`). Full detail,
including the CI-runner-freeze history behind it, is in
[web-viewer.md](web-viewer.md#composite-multi-colour-assembly-previews).

### Dovetail Joint System (toothbrush)

The toothbrush holder uses dovetail rails on the backplate and matching channels
on clip pieces. Clips slide onto the backplate from the top and are stopped by
a block at the rail bottom. A `dt_clearance` parameter (0.15 mm) controls
print fit tolerance.

### Bed-Splitting Pattern for Oversized Parts (nz-ski-fields, drawer-organiser)

When a printable part's footprint exceeds a target print bed, the module that
builds it takes a `split_parts`/`part_index`-style pair of parameters and
returns one re-centred slice via `intersection()` with a keep-box, rather than
shipping the oversized geometry as-is; `drawer-organiser` additionally ships
**dedicated piece renderables** for containers that exceed the print bed, cut
at hand-picked boundaries offset from the baseplate seams underneath so the
pieces glue up flush. Full derivation in
[model-projects.md](model-projects.md#cross-project-patterns).

### Interlocking Tile Seams (drawer-organiser)

Baseplate tiles butt together via a genderless barbed-tab seam (tabs on
+X/+Y edges, matching notches on -X/-Y) so any tile mates with any other tile
of the same edge length. Tabs sit at the centre of each cell, not the
cell-junction corners — a corner placement (issue #309) severed the tile's
perimeter rail. Full derivation and measured tolerances in
[model-projects.md](model-projects.md#cross-project-patterns) and
`drawer-organiser/layout.md`.

### Parametric Design Convention

All dimensions are declared as named variables at the top of each file with
unit comments (mm). Derived dimensions are computed from base parameters.
Physical measurements taken with calipers are noted in comments.

### In-Browser Parametric Customization

Renderable models can ship a sibling `<basename>.parameters.json` manifest
(`number`/`boolean` params only, schema-validated) that exposes a subset of
their OpenSCAD variables as live controls in the gallery viewer. The **⚙
Customize** button lazy-loads openscad-wasm, renders in a dedicated Web
Worker, and swaps the viewer's mesh — the precomputed STL stays the default
and re-rendering is explicit (never automatic), so the customizer degrades
gracefully if wasm fails to load. Adding one for a new model is just dropping
a `<basename>.parameters.json` next to the renderable `.scad`; CI picks it up
automatically. Full architecture, worker details, and known limitations are
in [web-viewer.md](web-viewer.md#in-browser-parametric-customization).

### Viewer Rotation

OpenSCAD uses Z-up coordinates; the Three.js viewers expect Y-up. There is a
single, unconditional rule for reconciling them (issue #382):

- **Every `.scad` source stays in native OpenSCAD Z-up.** Never add a top-level
  `rotate([-90, 0, 0])` for the viewer's benefit.
- **Every viewer applies `geometry.rotateX(-Math.PI / 2)` to every mesh** it
  loads instead — `index.html`, `embed.html`, and the standalone viewers —
  before the bounding-box maths, so camera framing and the cross-section
  slider operate on the corrected axes.

Keeping sources Z-up means the PNG thumbnails CI renders and the STLs users
download for slicing are both correct, while the viewers still show every
model upright. The rule is pinned by `scripts/test_scad_orientation.py` (no
top-level `rotate([-90, 0, 0])` outside its allowlist) and
`test_viewer_invariants.py`'s `ViewerRotationTests`. The **one** allowlisted
exception is `toothbrush/Toothbrush backplate.scad`, a genuine *print*
orientation (it lays an upright module on its back for the bed), not a
viewer hack — see [model-projects.md](model-projects.md#toothbrush) and,
for the reusable "author the profile already print-oriented" pattern,
[model-projects.md](model-projects.md#scanning-rig) (`phone_stand.scad`).

### Scan Reference Meshes (`scans/`)

Real-world objects photographed on the scanning rig can be brought into the
repo as design input, so a model can be built around one — `difference()` a
scanned toothpaste tube out of a holder body (issue #439). A raw scan isn't
directly usable: it's an open shell (not watertight, so OpenSCAD's CSG
rejects it), which `scripts/scan_reference.py` closes into a watertight,
size-budgeted (≤500 KB) reference mesh at `scans/<object>/<object>-reference.stl`.
`*.stl` is gitignored everywhere else, but `scans/**/*.stl` is carved back
out — a scan is *captured input data*, not a reproducible build output, the
same category as `nz-ski-fields/heightmap.png`. Meshes are platter-centred
millimetres and stay Z-up (see Viewer Rotation above). A renderable then
`import()`s one by relative path; `scripts/external_assets.py` bridges the
source-zip and parameter-manifest steps for it, and **a renderable that both
imports a scan and ships a `<basename>.parameters.json` fails validation**
(the in-browser customizer only stages `.scad`/`.png` files, so a
`../scans/…` mesh can't resolve there). Full contract in `scans/README.md`.

## Iterative Design Helpers

`scripts/render_view.py` renders any view of any `.scad` file to PNG during
active design work, without waiting on CI. It's an *agent-facing* tool by
design, not a persisted-artifact one (#202) — it produces no build artifacts
and is excluded from CI. Renders run under `scripts/capped-openscad.sh`
(`RENDER_MEM_MAX=2G`/`RENDER_TIMEOUT=300` by default). Full usage, view
presets, and what it does *not* check (mesh validation, interference,
bounding-box/min-Z numeric audit — CI-only gates) are in
[playbooks/iterate_with_render_view.md](../playbooks/iterate_with_render_view.md).

## Web Viewer (index.html)

A single-page application (no build tools, no framework, ES module JS,
Three.js loaded same-origin via import map) that fetches `models.json` and
presents a tree browser plus a stage of one to three viewer panes, defaulting
to a landing gallery of project cards when nothing is loaded. Deep links use
a `#project-slug/model-slug` hash grammar (`+` joins panes, `,` joins models
within a pane). `embed.html` is a minimal single-model variant for
iframe/OEmbed embedding; CI also generates self-contained standalone HTML
viewers (`site/standalone/`) and per-model OEmbed JSON (`site/oembed/`).
Visual design choices (palette, type, motion) are in [DESIGN.md](DESIGN.md).
Every feature — XSS-safety, the customizer, composite previews, cross-section
view, split panes and focus mode, deep links, QR codes, touch gestures, and
accessibility — is documented in detail in [web-viewer.md](web-viewer.md).

## Slugify Convention

A consistent `slugify()` function is used across all JS and Python code:
strip `.stl` extension, replace `[_\s]+` with `-`, lowercase. This must
stay in sync across `index.html`, `embed.html`, `scripts/oembed_helpers.py`,
and `scripts/generate-gallery.py`. The shared Python implementation lives
in `scripts/oembed_helpers.py`.

## Auto-Generated README Gallery

The `README.md` model gallery (between `<!-- gallery:start -->` and
`<!-- gallery:end -->` markers) is auto-generated by
`scripts/generate-gallery.py` on every main-branch push. The script reads
`site/models.json` and per-project `meta.json` descriptions to build a
thumbnail table. On PRs, the gallery script is smoke-tested (run then
reverted) to catch breakage. The CI commits the updated README with
`[skip ci]` to prevent infinite loops.

## Playbooks

Reusable how-to guides for common development tasks live in `playbooks/`.

- **`playbooks/iterate_with_render_view.md`** — how to use `render_view.py` for
  rapid visual inspection across multiple angles during active model design.
  Covers view presets, the `--y-up` flag for assemblies, and an explicit list of
  what `render_view.py` does _not_ do (mesh validation, interference checks,
  bounding-box/min-Z numeric audit — those are CI-only gates).
- **`playbooks/scan_a_capture.md`** — how to run `scan_pipeline.py` over a
  scanning-rig capture video or folder of stills to reconstruct a mesh. Covers the `nix develop
  .#scan` shell, the two-step platter-ellipse confirmation via
  `roi-preview.jpg`, the seven pipeline stages and their measured wall-clock cost at 720p and 4K, the
  `--mask-mode roi` no-ML fallback, how the platter's known 222 mm diameter
  sets the exported scale, capture guidance (the camera must not move, the scene must stay rigid, and the platter needs non-repeating marks), and
  the `--capture-mode holds` selector for step-and-hold captures on a marked
  platter.
- **`playbooks/preview_a_proposed_model.md`** — how to request a PR-less
  issue preview so proposed geometry renders on CI, and stays current with
  the plan, before it becomes issue implementation work.

## AI Agent Configuration

`AGENTS.md` is the canonical and only root agent guide; Claws inlines it into
every run. `.agents/*.md` role documents are layered on top of it. `AGENTS.md`'s
"Automation host policy" section is a verbatim copy of Claws' canonical
`HOST_POLICY_MARKDOWN` block, checked daily by Claws' `host-policy-scanner`; keep
the three canonical bullets word-for-word and add repo-specific host rules as extra
bullets below them. Claws — an autonomous agent service — manages this repo's
issues, PRs, and docs; see [claws-automation.md](claws-automation.md). Product intent
lives in [PRODUCT.md](PRODUCT.md); durable operator/automation gotchas that
belong to no feature doc live in [agent-notes.md](agent-notes.md).

Three subagent role definitions live in `.agents/` — `issue-refiner`,
`issue-implementer`, and `pr-reviewer` — each self-documenting the invariants
and output format for its stage of the issue→PR lifecycle. Read the relevant
one directly rather than a summary here.

## CI/CD Pipeline

`.forgejo/workflows/build.yml` runs on Forgejo Actions on push to `main` and
on PRs, on any `[container, linux]` runner (render memory caps are a
hard ceiling every eligible runner must exceed, see
[ci-pipeline.md](ci-pipeline.md)). Heavy uncached renders that are too big
for the runner are deferred to the on-demand `render-heavy.yml` on a
`ram-12g` runner instead of being OOM-killed. All tooling comes from this
repo's own `flake.nix` devShell, not the runner host. The pipeline renders
every `.scad` to STL, validates meshes and
metadata, records triangle/volume/bounding-box/min-Z validation numbers,
checks mating-part interference, generates thumbnails/QR
codes/standalone viewers/`models.json`, and deploys to S3 — PRs get a preview
deployment and an auto-generated comment. Dependency-graph, mesh, metadata,
and interference checks all use the **deferred enforcement** pattern:
failures are recorded early but only block the build at the very end.
Project spec pages (`pages/`) skip that pipeline: `.forgejo/workflows/pages.yml`
checks their figures and publishes them to the private pages host, with the
latest `main` build at `https://pages.home.bstjohn.net/3d-models/docs/main/`.
Main-branch build failures are monitored centrally by Claws'
`main-build-monitor` job, not a per-repo notifier workflow. Full step-by-step
detail, including every env var and validation rule, is in
[ci-pipeline.md](ci-pipeline.md).

## Configuration

| Item | Location | Notes |
|------|----------|-------|
| CI runner | `[container, linux]` in `.forgejo/workflows/build.yml` | Forgejo dind runner pods (fleet-infra `clusters/my-cluster/privileged-infra/forgejo-runner/`); each job gets a fresh container with a cold `$HOME` and nix store, providing only `nix`/`git`/`docker`; OpenSCAD, ImageMagick, ADMesh, qrencode, zip, Python 3, Node.js, and the AWS CLI all come from this repo's `flake.nix` `default` devShell, entered via `.github/actions/setup-nix` + the job-level `defaults.run.shell`. The job lands on any of the three pods (k3s 6g, ryzen and nas 12g per-job memory limits); a renderable marked heavy in `meta.json` `render_memory_gb` whose cache miss exceeds the runner's `RUNNER_JOB_MEMORY_GB` is deferred to `render-heavy.yml` on `[container, linux, ram-12g]` (ryzen or nas) and the build fails asking for a re-run once that has finished; the job container's memory limit is the backstop for an unmarked heavy render. Labels: [runner-labels.md](https://git.home.bstjohn.net/St-John-Software/fleet-infra/src/branch/main/docs/runner-labels.md). No `systemd-run` in the job container, so `capped-openscad.sh` uses its `ulimit -v` fallback |
| Render memory/time caps | `scripts/capped-openscad.sh`; `RENDER_MEM_MAX`/`RENDER_TIMEOUT` env in `build.yml` | Wraps every `openscad` call (STL render: `28G`/`3600s`, sized to the heaviest model's measured cost after the 2026-07-07 runner-freeze incident; thumbnails and orthographic views: `4G`/`120s`). Timeout (124) or SIGKILL (≥128) hard-fails the build before the "suspected library" heuristic can silently swallow it. `scripts/render_view.py` also invokes the wrapper, defaulting to `2G`/`300s` |
| OpenSCAD version baseline | `.openscad-version`; `nixpkgs-openscad` rev in `flake.nix` | Committed expected version string; CI warns on mismatch. OpenSCAD and its mesa come from the commit-pinned `nixpkgs-openscad` input, so only a deliberate PR changing that rev (plus this file, with a full re-render) moves it; see [ci-pipeline.md](ci-pipeline.md#4-check-openscad-version) |
| AWS deployment role | `secrets.AWS_ROLE_ARN` | OIDC role for S3 sync |
| S3 bucket path | `s3://www.bstjohn.net/3d-models/` | Production deployment target |
| PR preview path | `s3://…/pr-preview/pr-{N}/{SHA}/` | Per-PR, per-commit previews; deleted recursively by `pr-preview-cleanup.yml` when the PR closes; as a backstop the bucket's lifecycle rules (bstjohn-blog tofu) expire each object 30 days after upload |
| Issue preview path | `s3://…/issue-preview/{id}/{SHA}/` | PR-less issue-planning previews from `claws/preview-issue-{id}` pushes, with `preview-summary.json`; deleted recursively by `pr-preview-cleanup.yml` when the branch is deleted |
| Source zip naming | `site/<dir>-source.zip` | Per-project zip of git-tracked source files; referenced as `sourceZip` in `models.json` |
| Three.js version | `0.170.0` (`scripts/threejs_assets.py`; staged same-origin to `site/vendor/three/0.170.0/` by `scripts/fetch_threejs.py`, import maps in `index.html`/`embed.html`) | STLLoader + OrbitControls; all three assets SHA-256 verified before staging, and `generate-standalone.py` inlines the same verified bytes; unpinned/malformed hash is a hard failure |
| Viewer max pixel ratio | `MAX_PIXEL_RATIO = 1.5` in `index.html`, `embed.html`, `generate-standalone.py` | Caps Retina drawing-buffer cost; MSAA (`antialias: true`) kept |
| Viewer render policy | On-demand (`invalidate()` / `needsRender`); rAF loop suspends after ~90 idle frames; `powerPreference: 'low-power'` | Issue #341 — continuous rAF rendering overheated client laptops. Any external scene/material mutation must call `viewer.invalidate()` (see [web-viewer.md](web-viewer.md#render-budget)) |
| OpenSCAD resolution | `$fn = 64` | Set per-file in `.scad` sources |
| Thumbnail size | `800x600` | Set in build.yml render step |
| OG hero image | `og-hero.png` (1200x630) | Composited by CI from one thumbnail per project (5x3 grid, max 15); stable URL, not cache-busted |
| Structured data | `<!-- __STRUCTURED_DATA__ -->` in `index.html` | Replaced by CI with Schema.org JSON-LD |
| OEmbed links | `<!-- __OEMBED_LINKS__ -->` in `index.html` | Replaced by CI with `<link rel="alternate">` tags |
| Filament colors | `filament-colors.json` | 8 preset colors; Blue is default. Single source of truth loaded by `index.html` at runtime and injected into standalone viewers at build time by `generate-standalone.py` |
| Analytics | Plausible-format script tag in `index.html` and `embed.html` | Posts to `a.bstjohn.net`, `data-domain="bstjohn.net"`; cookieless; received by production-infra's first-party `analytics-collector` (Postgres). Standalone viewers (`site/standalone/`) deliberately omit it so they stay self-contained/offline |
| Browser RUM | Grafana Faro `2.14.0` (`scripts/faro_assets.py`; staged same-origin to `site/vendor/faro/2.14.0/` by `scripts/fetch_faro.py`) | App `3d-models`, posts to `a.bstjohn.net/rum/3d-models/collect`; Web Vitals and JS errors only, no session tracking, user or storage ids, query/fragment stripped; live gallery only (no previews), standalone viewers omit it. See [observability.md](observability.md#metrics) |
| Touch hint timeout | 5000 ms in `showTouchHint()` | Fade-out delay for gesture overlay |
| Zip bundle threshold | 2+ STL files per project | Single-file projects don't get an STL zip; all projects get a source zip |
| Deep link format | `#project-slug/model-slug`, panes joined by `+`, models within a pane by `,` | URL hash routing; legacy `#project/model` and `#project` links parse unchanged |
| Landing gallery ordering | `__LANDING_ORDER_START__`/`__LANDING_ORDER_END__` block in `index.html` | `interestScore` (0–7, from `models.json` fields) + `recencyScore` (0–2, from `updated`); ties break on date then name. Pinned by `scripts/test_landing_order.mjs` |
| QR code style | `-s 8 -m 2`, `E0E0E0` on `1A1A2E` | Module size 8, margin 2, dark theme colors |
| Print-time heuristic | 0.2mm layers, 50mm/s, 5x multiplier | Conservative defaults; volume fallback for flat models |
| Metadata schema | `meta.schema.json` (JSON Schema draft 2020-12) | Validated in CI; `description` required, all others optional |
| README gallery markers | `<!-- gallery:start -->` / `<!-- gallery:end -->` | Auto-replaced by `scripts/generate-gallery.py` |
| Standalone viewer cache | `$HOME/.cache/3d-models/threejs` (override `ASSET_CACHE_DIR`) | Host-level cache for the upstream Three.js downloads, shared by `fetch_threejs.py` and `generate-standalone.py`; lives outside the checkout so `actions/checkout`'s `git clean -ffdx` can't wipe it, and is consulted before the network when the SHA-256 pin matches (issue #460) |
| Render cache | `$HOME/.cache/3d-models/render` (override `RENDER_CACHE_DIR`, disable `RENDER_CACHE_DISABLED=1`) | Content-addressed STL cache, local to the job container; key = SHA-256 over transitive include/use chain + binary assets + OpenSCAD version + `CACHE_VERSION` via `scripts/render_cache.py`; pruned at 30 days by mtime |
| S3 render cache | `s3://www.bstjohn.net/3d-models/render-cache/` (main pushes) and `render-cache-pr/` (PR and issue-preview runs) | Backs the render cache across cold job containers: fetched per key on a local miss, each miss uploaded as it lands so a timed-out cold run still makes progress; main never reads `render-cache-pr/`; best-effort when AWS credentials fail; both excluded from the main deploy's `--delete`; the bucket's lifecycle rules (bstjohn-blog tofu) expire `render-cache/` entries 365 days and `render-cache-pr/` entries 90 days after upload |
| Interference check | `mating_pairs` in `meta.json` | Pairs of STL filenames validated by `check_interference.py` using `trimesh` + `manifold3d` |
| Interference threshold | overlap volume > 0 | Any geometric overlap between mating parts is a failure |
| Interference output | `site/interference.json` | Per-pair results with overlap volume in mm³, shown in PR comment table |
| Parameter manifest schema | `parameters.schema.json` (JSON Schema draft 2020-12) | Validated in CI; only `number` and `boolean` types permitted; strings forbidden to avoid `-D` shell-quoting issues |
| openscad-wasm version | `scripts/fetch_openscad_wasm.py` | Pinned to release `2022.03.20` (non-threaded build, no COOP/COEP headers required); staged into `site/openscad/` with SHA-256 verification; unpinned/malformed hash is a hard failure |
| Source staging | `site/sources/<project>/` | All `.scad` files, validated manifests, and binary render assets (`.png` files whose basename appears in a sibling `.scad`) copied here by CI (`external_assets.py --stage`); per-project `manifest.json` lists each project's transitive include chain as project-relative paths (`../<other>/<lib>.scad` for a cross-project include) for browser discovery |
| External libraries | none vendored | See [OPENSCAD_LIBRARIES.md](OPENSCAD_LIBRARIES.md) for a catalogue of available libraries |
| Favicon | `favicon.svg` (repo root) | SVG cube glyph on `#1a1a2e`; copied to `site/favicon.svg` by CI |
| Web app manifest | `site.webmanifest` (repo root) | PWA metadata; copied to `site/site.webmanifest` by CI |
| robots.txt | `robots.txt` (repo root) | Served at `/3d-models/robots.txt`; crawler-authoritative copy requires origin-root infra |
| llms.txt | `llms.txt` (repo root) | AI agent discoverability; served at `/3d-models/llms.txt`; same sub-path caveat |
| sitemap.xml | Generated by CI "Generate sitemap.xml" step | Lists gallery root + all standalone viewer URLs, each with a `<lastmod>` from the project's last-commit date; deployed to `site/sitemap.xml` |
| Dependency updates | St-John-Software/fleet-infra `apps/renovate/configmap.yaml` | fleet-infra Renovate covers this repo: the SHA-pinned actions in `.forgejo/workflows/` and `flake.lock`'s `nixpkgs` get update PRs, the latter through `renovate.json` enabling the `nix` manager; `renovate.json` disables it for the commit-pinned `nixpkgs-openscad` input, which moves only in a deliberate PR; see [security.md](security.md#known-gaps) |

## Related repositories

Claws generates this section from verified evidence only — `deploys` entries in `claws.json`, workflow dispatches, container image references in YAML manifests, and OIDC trust-policy subjects in Terraform/OpenTofu files. To change it, edit that evidence, not this section.

**Deployed, configured or provisioned by:**

- [St-John-Software/aws-account](https://git.home.bstjohn.net/St-John-Software/aws-account): [`tier2/3d-models.tf`](https://git.home.bstjohn.net/St-John-Software/aws-account/src/branch/main/tier2/3d-models.tf) (provisions, declared)
