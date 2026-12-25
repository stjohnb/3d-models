# Gallery experience

**Reference.** Read this when changing how visitors find, inspect, customize,
or download models. For product privacy read [publication-safety.md](publication-safety.md);
for technical viewer behavior read [../web-viewer.md](../web-viewer.md).

## Problem

As the collection grows, visitors need a calm, usable way to explore models
without making the gallery expensive to run on ordinary hardware.

## Users

Visitors browse and download models on desktop and mobile devices; the
maintainer also uses the gallery to inspect current designs.

## Requirements

### Existing model links must continue to resolve after gallery redesigns

Navigation and presentation may change, but previously shared model links must
remain usable.

**Why:** the owner explicitly required continuity when the viewer was redesigned.

### The gallery must prioritize current and interesting models while retaining the full collection

The landing experience should surface recent or substantial projects first,
without hiding older or simpler models from discovery.

**Why:** a growing collection needs a useful first view, not an arbitrary list.

### Viewing multiple models must remain possible without an always-on rendering cost

Visitors may compare or compose models, while idle and unopened views should
avoid disproportionate heat and battery use.

**Why:** the owner wanted multi-model viewing and reported that the page
overheated a 2019 laptop.

### Print notes and descriptions must yield space to the model view by default

Supplementary prose should be available but initially collapsed where it would
reduce viewing space.

**Why:** the owner asked to give the actual model more room.

### The viewer must stay fully visible on phone-width screens

At widths of about 360-430 px, on a fresh load and after resizing down from desktop (or rotating a tablet), the closed sidebar is fully off-screen, the toolbar and pane are completely visible with no horizontal scroll or clipping, and the control rows wrap cleanly.

**Why:** a feature review captured a 390 px viewer with a sidebar sliver, a clipped "Layout" label and a clipped pane edge on every model page (2026-11-06); the owner treats resize paths as in scope.

### Shallow surface detail must be readable at the default view

Raised or engraved detail about 1 mm deep, such as lettering, must read
clearly in every viewer (gallery, embed and standalone) at the default camera
position on desktop and phone, without orbiting to find a raking angle, and
without making dark filament colours, composite assemblies or the cross-section
view look worse.

**Why:** the owner reported the toaster-lid nameplate's 1.2 mm raised
lettering as unreadable tone-on-tone marks on a phone (2026-12-20).

### A visitor must be able to share the view on screen, and the link must preview as that model

The gallery viewer has a visible Share control on desktop and phone that hands
out a link reopening the current view (including multi-pane views) and clearly
confirms the link was shared or copied. The shared link unfurls in chat apps and
social networks with that model's own title, description and image, not the
generic gallery card, and never changes what is in the address bar.

**Why:** the owner asked for an easy way to share the model being viewed, with
a page-specific social preview (2026-12-21); copying the address bar is awkward
on a phone and fragment links always unfurl as the generic gallery.

## Non-goals & rejected ideas

### Do not add maturity badges or an automatic print-orientation indicator

The gallery must not present speculative lifecycle labels or rigid orientation
metadata.

**Why:** these ideas are recorded as rejected by the maintainer.

### Do not add social-network share widgets or change the hash format for sharing

Sharing uses the device's share sheet or a copied link, with no third-party or
per-network buttons. The gallery's `#project/model` hash format is unchanged; the
generated share pages forward to it.

**Why:** the owner's request was a simple way to share the view; these were set
out of scope.

## Open questions

- Which additional accessibility improvements are most valuable for the model browser?
