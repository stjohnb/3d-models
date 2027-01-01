# Agent notes

**Depth: Reference.** Read this when you need a durable operator/CI/Claws
automation gotcha that isn't tied to one feature doc — e.g. how Claws review
signals appear, or PR-branch automation quirks. If your question is about a
specific subsystem (CI steps, viewer behavior, a model), read that doc
instead.

Durable, hard-won facts refined from agent memory stores and re-verified
against the current repo behavior.

## Claws review signals live in issue comments, not GitHub reviews

The Claws Reviewer posts verdicts as PR issue comments, not formal GitHub
reviews. The stable markers are in the comment body itself:
`*— Automated by Claws · Reviewer —*`, `Reviewed commit: <sha>`, and
`review-result: ...`. If you are waiting on Claws review status, poll PR
comments and confirm the reviewed SHA matches the current head; the reviews API
can stay empty even when Claws has already spoken.

Rationale: this repo's automation is comment-driven in practice, so tools or
agents that look only at GitHub review objects can misread a PR as unreviewed.

## "Claws Problematic" is label plus marker comments

The problematic-PR state is not represented only by the `Claws Problematic`
label. The automation also leaves marker comments such as
`problematic-pr-marked` and `problematic-pr-diagnosis-report`, and those are
part of the state the bot chain keys off.

Rationale: clearing only the label can leave the discussion history in a state
that still misleads follow-on automation or human triage.

## A push can occasionally produce no workflow run

Very rarely, a push to a PR branch creates no Actions run at all: no running
job, no failed job, no approval-pending state. If CI appears silent after a
push, check whether any run exists for the head SHA before assuming the queue is
just slow.

Rationale: this failure mode looks like "CI is still starting" unless someone
explicitly checks for the absence of a run.

## A long-running preview build is not a stuck queue

Symptom: an issue preview's `build.yml` run looks stuck because its run page
has been open for 15 minutes.

Cause: Forgejo shows queued and running time as one span. In the runs API, a
run whose `started` is `0001-…` is queued; any other status is running or
finished. Run 337 queued 3m52s and then spent 14m54s on a cold render.

Rule: run `scripts/request-issue-preview.sh --status <id>` before calling a
preview build stuck; it splits queued from running time and, for a waiting
run, names the likely cause.

## CAD benchmark lesson: prefer numbers for functional checks

ModelRift's CadQuery vs OpenSCAD benchmark found that both tools could produce
printable functional parts, but the failures that mattered were caught by
independent numeric inspection rather than screenshots. The repo's matching
rule is: for new or changed geometry, issue plans and PR review should cite the
preview comment's mesh validation and interference numbers when function or fit
is at stake, not just "the render looks right."

Rationale: renders are still useful for massing and orientation, but deleted
geometry, bad bounds, non-manifold meshes, and declared mating-part overlap need
numeric checks before they are treated as resolved.

## A deliberate push to a Claws PR branch can get reverted

The Review Addresser bot can read an intentional, unusual commit pushed to a
Claws-managed PR branch (e.g. a temporary render-cap raise for testing) as an
un-reverted experiment and revert it. If you need to push something deliberate
but unusual to such a branch, say so defensively in the commit message and any
in-file comments (e.g. "DELIBERATE VALUES — do not lower without ..."), or
expect it to get reverted. If a revert war starts anyway, re-running a
cancelled run from the Forgejo Actions tab re-executes the original commit without touching the branch, which
sidesteps the back-and-forth.

Rationale: observed costing hours of confusion during the 2026-07-07 incident
(see the render-cap incident in `docs/ci-pipeline.md`'s Design Decisions).

## An issue preview must not set `hero` for an unlisted project

`scripts/test_generate_gallery.py` pins every project's `hero` in
`EXPECTED_HEROES`, and the unit-test step fails the whole build before
anything renders. An issue preview cannot carry that test entry, so a new
project's preview `meta.json` must leave `hero` out; add it, with the
`EXPECTED_HEROES` entry, in the implementing PR.

Rationale: busy-board-enclosure preview `609fbb24` went red on this alone.

## GitHub era: git on the automation host needed the gh credential helper

`origin` is now the Forgejo repo
(`https://git.home.bstjohn.net/St-John-Software/3d-models`), and `gh` cannot
reach it; this note applies only to any remaining github.com remote (the
archived repo or the public `stjohnb/3d-models` snapshot).

The host's `~/.config/git/config` sets `credential.helper = libsecret`, which
needs a D-Bus Secret Service the host lacks (no `/etc/machine-id`), so any
authenticated `git fetch`/`git push` to GitHub — including
`scripts/request-issue-preview.sh`'s push — fails with `fatal: could not
read Username for 'https://github.com'`. Prefix the command with:

```bash
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=credential.helper \
GIT_CONFIG_VALUE_0='!gh auth git-credential'
```

`gh` itself is already authenticated. With the override in place, libsecret
still prints `CRITICAL **: could not connect to Secret Service` lines to
stderr; that noise is harmless.

Rationale: observed while planning issue #clw_01M3AJ8ZJ3X8TFP8JE8N0FMBN8 —
without the override, every `git push`/authenticated `git fetch` from the
automation host fails before reaching the interesting error.

## Runner LD_LIBRARY_PATH can shadow a flake's own libraries

Symptom: a devShell tool exits 1 with `version 'GLIBC_2.43' not found
(required by /run/current-system/sw/share/nix-ld/lib/libglib-2.0.so.0)`; a
step that captures the first invocation into a variable under `set -e` shows
no output at all (run 37439885318).

Cause: the nixos-config runner sets `extraEnvironment.LD_LIBRARY_PATH` to the
nix-ld lib dir, and the host nixpkgs became newer than this repo's
`flake.lock`. `LD_LIBRARY_PATH` beats nix RUNPATH.

Rule: `build.yml` keeps `LD_LIBRARY_PATH: ""` at workflow level, and never
captures a tool's first invocation silently into a variable under `set -e`.

## Never add a tier-labelled job to `build.yml`

Symptom: every PR check stays pending while ryzen and nas are powered off,
even though the tiered job's `if:` is false.

Cause: Forgejo sets a job whose `needs` succeeded to Waiting and evaluates
its `if:` on the runner that picks it up, so a job labelled
`[container, linux, ram-12g]` (or any tier above the always-on
thinkcentre's `ram-6g`/`disk-40g`) waits for ryzen or nas before it can
skip. See [runner-labels.md](https://git.home.bstjohn.net/St-John-Software/fleet-infra/src/branch/main/docs/runner-labels.md).

Rule: `build.yml` stays on `[container, linux]`. Work that needs a big
runner goes in a separate `workflow_dispatch` workflow, as
`render-heavy.yml` does (docs/ci-pipeline.md, "Heavy renders").

## Garage publishes must not inherit the OIDC session env

Risk: an `aws s3` call to `s3.home.bstjohn.net` signs with an AWS session
token Garage never issued, even though the `PAGES_S3_*` secrets are set.

Cause: `configure-aws-credentials` exports `AWS_SESSION_TOKEN`,
`AWS_REGION` and friends into the job env for every later step; step-level
`env:` overrides the key pair but the stale session token still rides
along to Garage.

Rule: spec-pages publish and delete steps run in a workflow without that
action (`pages.yml`) or before it (`pr-preview-cleanup.yml`'s "Delete spec
pages prefix"); `test_pages_workflow.py` pins the order.

## Garage rejects CRT-signed deletes

Risk: every `aws s3 rm` against `s3.home.bstjohn.net` fails with
`InvalidRequest … signed header content-length is not present`, while
uploads still succeed.

Cause: awscli 2.39's default CRT transfer client signs `content-length` on
the bodyless `DELETE`, and Garage rejects that signature.

Rule: every Garage AWS config sets `preferred_transfer_client = classic`
under `s3 =`; `test_pages_workflow.py` pins it.

## Cross-project includes need the tooling on `main`

Symptom: an issue preview (or any branch cut from an older `main`) whose
model includes another project's library by relative path
(`include <../drawer-organiser/_drawer_organiser.scad>`) aborts in
`scripts/scad-dep-graph.sh` with `node_id[$target]: unbound variable`, and its
customizer 404s on the library.

Cause: before issue clw_01M4R6ED006HYSY6F15NMYHMGD the graph script keyed
targets by the unnormalised `dir/../other/x.scad` path, and the customizer
staging and manifest check assumed each project was self-contained. A preview
branch cannot carry script fixes, so plan previews of a new cross-project
include inside the including project until this tooling is on `main`.

Rule: a new shared library is included by relative path, never copied. If the
chain gains a file type the browser cannot stage (anything but `.scad`/`.png`),
the including renderable must drop its `.parameters.json`.

## home-model dimensions are owned by the house repository

Symptom: a change to a figure in `home-model/_house_dimensions.scad` fails
`scripts/test_home_model_dimensions.py` with a body-hash mismatch, or a value
set in `_home_model.scad` fails it as a reassigned exported name.

Cause: that file is a generated copy of the private `St-John-Software/house`
repository's `exports/3d-models/_house_dimensions.scad`, which also feeds
home-assistant-config and Garden. A local edit would fork the three consumers.

Rule: change the dimension in the house repository's `house.yaml`, let its export land
on `main`, then copy the file byte-for-byte (Forgejo raw API with
`$CLAWS_FORGEJO_READ_TOKEN`). Never edit it or shadow its names here; see the
home-model section of [model-projects.md](model-projects.md).

## Scan pipeline capture and run gotchas

Facts from the first real runs of `scripts/scan_pipeline.py`; the stage and
rig mechanics live in [model-projects.md](model-projects.md).

- Never run two OpenMVS densifies over the same work dir: they share depth-map
  filenames, corrupt each other, and the survivor wedges (frozen CPU time,
  images "paired with 0 views").
- iPhone transfers can silently downscale 4K video to 720p (about 3.6 Mbps
  bitrate is the tell). Use "Export Unmodified Original"; 720p output is
  proof-of-concept quality only.
- If the object moves mid-capture, re-record: the mapper merges incompatible
  poses and reports "registered" frames that still reconstruct as garbage.
- A step-and-hold capture processed as `continuous` selects frames with hands
  on the platter. Montage a spread of masked frames to spot it, then re-run
  with `--capture-mode holds --from frames --force`.
- Platter ellipses auto-suggested from the first frame trace the object's
  salient bounding box, not the platter; iterate with candidate overlays.
- Low camera elevation (ry/rx well under about 0.64) foreshortens the platter
  numerals, so low-texture objects stop registering while feature-rich ones
  still do. Camera elevation is `atan((boost_floor_h + 82) / distance)` with
  `ry/rx = sin(elevation)`; solve for `boost_floor_h` before proposing a lift
  change and state whether the setback spacer is fitted.
- A CI job that fails with no failed step and no logs is a dead or frozen
  runner, not a code failure; check runner health before re-running.
