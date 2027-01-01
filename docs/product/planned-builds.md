# Planned real-world builds

**Reference.** Read this when changing a scale model of something the owner
plans to build (house, garden room, climbing frame) or its spec page. For
rules that apply to every model read [printable-models.md](printable-models.md).

## Problem

A planned structure needs checking in 3D, and its buying and design decisions
recording, before money is spent.

## Users

The maintainer, who will build what is modelled.

## Requirements

### Scale models of planned builds are drawn in real millimetres and scaled at the end

A model of something the owner plans to build (house, garden room, climbing
frame) uses real-millimetre named dimensions with a `scale_denominator`
applied at the end, declares print-size features as printed mm times the
denominator, and splits printable parts from a viewing-aid assembly.

**Why:** the owner wants to check the layout in 3D and in the hand before
building it, and the same source must survive a scale change.

### The house's real-world dimensions come from the single canonical house definition

The house, plot and garden-room model takes its real-world dimensions from the
private house repository's exported definition rather than hand-held
constants; disagreements between repos are resolved against the architect
drawings, and unsettled figures stay marked unverified.

**Why:** the same layout was transcribed by hand into three repos in different
frames and had silently drifted; the owner wants one source of truth that this
repo (the most accurate copy) consumes.

### A planned-build model uses real timber sections and ships with a priced cut list

The climbing-frame model uses finished planed (PAR) timber sizes, not nominal
sizes, and carries a hand-written cut list with stock lengths and local
merchant prices, plus a short beam check marked as not an engineer's check.

**Why:** the owner intends to build it and needs to buy the right stock.
The frame deliberately has no canopy, guard rails or infill above the deck.

### The climbing-frame slide bay is sized for real 1.5 m-deck slides

The slide and ladder are centred in a bay opening wide enough for the common
480-506 mm wave slides, and the frame's overall length grows to fit (2611 mm);
the earlier 2.5 m limit no longer applies. Swing-bay clearances are kept.

**Why:** the owner decided on 2026-10-20 that the bay follows the products that
will actually be bought, not the nominal 500 mm deck in the first issue.
**Supersedes:** the original 2.5 m footprint of the climbing frame.

### A planned build keeps its design record as a private spec page

Each project with a real-world build keeps its design record (agreed
geometry, drawings, structural checks, sourcing and costings, and the
issues and PRs that built it) as a self-contained static spec page under
`pages/<project>/`, with the scripts that generate its figures and run its
checks beside it. CI publishes it only to the private pages host, never the
public site, from `main` and from every pull request.

**Why:** the prices and the home garden layout are private, and the record
must change in the same pull request as the model or cut list so the
reviewer sees both.

## Non-goals & rejected ideas

None recorded beyond the general ones in [printable-models.md](printable-models.md).

## Open questions

None recorded.
