# Printable models

**Reference.** Read this for the rules every physical model follows. For one
family read [electronics-enclosures.md](electronics-enclosures.md),
[household-and-storage.md](household-and-storage.md) or
[planned-builds.md](planned-builds.md). For implementation details read
[../model-projects.md](../model-projects.md).

## Problem

Useful household, workshop, and hobby objects often need a replacement or a
fit-specific solution that commercial parts do not provide.

## Users

The maintainer is the primary printer and tester. Visitors may download models
and need the same practical guidance to make a successful print.

## Requirements

### Model fit must be refined from physical measurements and test prints

Use named, adjustable dimensions and accept subsequent measured corrections to
fit, clearance, and geometry rather than treating an initial issue as final.

**Why:** physical parts, drawers, and printers reveal constraints that are not
reliably known before the first print.

### Every intended printable component must be directly downloadable

An assembly preview must not be the sole way to obtain a constituent part.

**Why:** the maintainer needs to print individual replacement and organizer
pieces without extracting them from an assembly.

### Printing guidance must remain free-text and model-specific

Models may provide practical slicer and printer advice as prose, rather than a
new structured orientation or support taxonomy.

**Why:** non-obvious print advice matters, while structured print metadata was
explicitly rejected as premature and too rigid.

### Small utility models start from the owner's rough size and a plain design

A resistor box, component box or replacement peg takes the stated size (e.g. 70 x 100 x 70 mm box; peg hole 6 mm deep) and is only made fancier when clearly better.

**Why:** the owner supplies rough dimensions and photos and expects a sensible default.

### A replacement model must preserve the installed interfaces that already fit

When modifying an installed assembly, retain unchanged mating bases, hooks, or
locations unless the reported failure requires changing them.

**Why:** the owner has printed and relies on existing companion parts, such as
the toothbrush base and tray connection.

## Non-goals & rejected ideas

### Never derive model outlines by tracing a reference photograph

Reference photos may inform measurements, but are not a geometry template.

**Why:** prior attempts produced poor, unstable shapes; measured parametric
design is the accepted approach.

### Do not reintroduce rejected toothbrush-grip changes

Drying spikes may be improved independently, but the rejected grip approach
must not return without a new owner decision.

**Why:** the owner said that approach would not work.

### Do not build the UniFi in-wall access point spacer without a new owner request

A spacer box for the UniFi U7 In-Wall access point was requested and then
closed as not planned on 2026-12-21.

**Why:** it was closed before any plan was approved; no reason was recorded.

## Open questions

- Which future real-world objects need scan references rather than direct measurement?
