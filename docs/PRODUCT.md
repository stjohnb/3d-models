# Product requirements

**Entry point.** Read this first when planning a feature or deciding whether a
change belongs in this repository. It states what the collection and gallery
must do and why; use the area table to find the applicable constraint, then
read [OVERVIEW.md](OVERVIEW.md) for implementation context.

This is a personal collection of useful, printable objects and a gallery for
finding, inspecting, and downloading them. It is for the maintainer making and
iterating on physical prints, and for visitors who need an understandable,
safe way to view and reuse the models.

## Goals

- Deliver practical, printable models that can be refined from real measurements and test prints.
- Make models easy to discover, inspect, customize where useful, and download.
- Publish reusable source without exposing private material or image metadata.
- Keep the supporting workflow proportionate to a personal hobby repository.

## Non-goals

- Replacing measured parametric design with photo-outline extraction.
- Adding speculative process machinery, badges, or generated-artifact history.
- Adding structured printing-orientation metadata or automatic site promotion before its pilot is accepted.

## Areas

| Area | Read this when | Doc |
|---|---|---|
| Printable models | Rules every model follows: fit, downloads, print guidance | [product/printable-models.md](product/printable-models.md) |
| Electronics enclosures | Changing the heating controller, busy board or RF433 housings | [product/electronics-enclosures.md](product/electronics-enclosures.md) |
| Household and storage | Changing organisers, dispensers, trays, shelves or lids | [product/household-and-storage.md](product/household-and-storage.md) |
| Planned builds | Changing the house or climbing-frame models and spec pages | [product/planned-builds.md](product/planned-builds.md) |
| Scanning | Changing the scanning rig, capture process, or scan references | [product/scanning.md](product/scanning.md) |
| Gallery experience | Changing discovery, viewing, downloading, or print guidance | [product/gallery-experience.md](product/gallery-experience.md) |
| Public publication | Publishing source or handling images and privacy | [product/publication-safety.md](product/publication-safety.md) |

## Cross-cutting constraints

- CI failures must be fixed at their source; unrelated-looking failures are not grounds to bypass a check. **Why:** a green merge must mean the delivered build is healthy.
- Research work must produce the agreed repository change, not merely restate findings. **Why:** the owner asked for action rather than summaries.
- Keep tooling and process lean until a concrete need exists. **Why:** this is a hobby repository, not an enterprise platform.
- Treat incomplete dimensions as a normal starting point and incorporate corrections from real prints. **Why:** fit and measurements are learned iteratively.
- The Forgejo repository is canonical; the GitHub copy is archived and never authoritative. **Why:** the owner migrated the fleet to Forgejo and wants no dual-forge drift.
- Deploys and previews must keep the existing public URL layout and preview-summary contract. **Why:** the Claws issue-preview sync and published links depend on it.
- Issue previews are PR-less: candidate geometry is rendered by CI, never on the planner host, and cleaned up when the issue is Refined or closed. **Why:** preview PRs went stale, cluttered PR lists and leaked storage.
- CI builds must run on any `[container, linux]` runner, not a single pinned machine; only heavy renders wait for a `ram-12g` runner via `render-heavy`. **Why:** one host's outage must not block all CI; the owner accepted the memory-cap trade-off on small runners.
- Simple requests (a plain storage box, a replacement peg, a drawing conversion) start from the owner's stated dimensions and a simple design unless a clearly better approach exists. **Why:** the owner gives rough sizes and expects a sensible default rather than questions.
- Site-review findings for the published gallery are filed as issues in this repository, so the repo's Claws config must keep accepting the site-visit issue filer. **Why:** findings filed in another repo would be planned as that repo's work; each site's issues belong in the repo that owns the site.
- Gallery analytics and real-user monitoring must stay cookie-free and persist no session or user identifiers, and must not lose the page and event metrics collected before the move to the first-party collector and Grafana Faro. **Why:** the owner replaced the costly self-hosted Plausible stack to cut operating burden, and the privacy pages promise no cookies or cross-site tracking.
