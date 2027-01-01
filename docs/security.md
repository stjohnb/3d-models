# Security policy

**Depth: Reference.** Read this before adding a secret, dependency, action,
external asset or publish target. For logging and analytics read
[observability.md](observability.md) instead.

This is the repo's security policy under the St-John-Software security contract
(<https://git.home.bstjohn.net/St-John-Software/claws/src/branch/main/docs/security-contract.md>).
Each subsection gives this repo's real answer, or `does not apply` with the reason.

## Security

### Scope

The repo ships OpenSCAD sources and a static Three.js gallery. It is detected as
firmware/hardware but builds no firmware: the enclosures are models only. It runs
no long-running service, server or database.

- `build.yml` syncs the gallery to `s3://www.bstjohn.net/3d-models/`, served
  publicly at `https://www.bstjohn.net/3d-models/`, with `pr-preview/` and
  `issue-preview/` prefixes.
- `pages.yml` publishes spec pages to the Garage host `pages.home.bstjohn.net`.
- `scripts/sync_public_snapshot.py` builds a sanitised mirror that the
  maintainer pushes by hand to `github.com/stjohnb/3d-models`.
- CI runs on Forgejo `[container, linux]` runners; `render-heavy.yml` runs on
  `[container, linux, ram-12g]`.

### Dependency and image vulnerabilities

No container image is published (there is no Dockerfile and no image push), so
the image scan gate does not apply.

`.forgejo/workflows/browser-asset-scan.yml` checks the pinned Three.js version
(`scripts/threejs_assets.py`) and the pinned Grafana Faro SDK with the
exact-version packages its bundle inlines (`scripts/faro_assets.py`) against
the public OSV database on relevant PRs,
on `main` and weekly, and fails on an advisory not covered by a `.vex/`
statement. Two dependency sets are unscanned:

- the nixpkgs toolchain locked by `flake.lock`, both the `nixpkgs` and the
  `nixpkgs-openscad` sets (CI-only; accepted gap 2);
- openscad-wasm `2022.03.20`, pinned in `scripts/fetch_openscad_wasm.py`
  (accepted gap 3).

All three browser assets (Three.js, Faro, openscad-wasm) are
SHA-256-verified before staging.

Rule for new changes: any workflow that starts publishing a container image must scan it before the push with trivy (`--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1`), failing on a fixable High or Critical finding not covered by a `.vex/` statement.

### Accepted findings

The browser asset scan honours `.vex/` OpenVEX `not_affected` statements,
matched by advisory id or alias and the product purl `pkg:npm/three@<version>`.
A statement without a justification and an impact statement is a scan failure.
None exist yet, so there is no `.vex/` directory.
Rule for new changes: an accepted finding is an OpenVEX `not_affected` statement
under `.vex/`, with a justification and an impact statement.

### Secrets

- `vars.AWS_ROLE_ARN`: the production role ARN (a non-secret repo-level
  Actions variable, declared as a literal value in fleet-infra
  `migrations/forgejo-actions-secrets.json` via `task actions-secrets:add`,
  not in SOPS). `build.yml` and `render-heavy.yml` assume it only on `main`;
  their other runs, and every `pr-preview-cleanup.yml` run, assume the preview
  role, whose ARN is the same value plus `-preview`. Both go through Forgejo
  OIDC with `configure-aws-credentials`. There are no long-lived AWS keys.
- `PAGES_S3_ACCESS_KEY_ID` / `PAGES_S3_SECRET_ACCESS_KEY`: repo-level Actions
  secrets holding this repo's own Garage key `pages-ci-3d-models`, which can
  read and write only the `pages-3d-models` bucket. fleet-infra migration
  `0125-pages-repo-buckets.sh` mints and pushes it (fleet-infra
  `docs/pages.md`); no org-level copy exists. Used by `pages.yml` and
  `pr-preview-cleanup.yml`.
- `secrets.GITHUB_TOKEN`: Forgejo's automatic job token, used for PR comments,
  the gallery commit and dispatching `render-heavy.yml` (`build.yml`,
  `pages.yml`).
- The gitignored local `.mcp-claws.json` holds `HOME_ASSISTANT_TOKEN` and
  `CLAWS_MCP_AUTH_TOKEN`. The public snapshot uses a tracked-files-only manifest
  and a secret-pattern denylist, which keep these out of the mirror.
- `claws.json` `issueFiler.tokenSha256` is a hash only.

Rule for new changes: never commit credentials, Wi-Fi passwords or API keys in
SCAD, `meta.json` or scripts.

### Supply chain

- Remote actions are pinned to full commit SHAs with `# vX.Y.Z` comments;
  the workflow files hold the current versions.
- The toolchain comes from `flake.nix`, locked by `flake.lock`. admesh is
  fetched by URL with a hash. OpenSCAD and the mesa it loads come from a
  second input, `nixpkgs-openscad`, pinned to a fixed nixpkgs commit in its
  URL.
- The browser assets are pinned by version and SHA-256; an unpinned hash is a
  hard build failure.
- `.openscad-version` records the expected OpenSCAD version.
- Freshness is automated by Renovate (fleet-infra weekly CronJob, Sundays 19:00
  Europe/London): a grouped `actions` PR for the SHA pins in
  `.forgejo/workflows/`, and, through `renovate.json` enabling the `nix`
  manager plus lock-file maintenance, PRs for `flake.lock`'s `nixpkgs`.
  `renovate.json` disables Renovate for `nixpkgs-openscad`, so OpenSCAD and
  its mesa get no automated freshness: they move only in a deliberate PR that
  changes the rev and `.openscad-version`. Rule for new changes: pin new
  dependencies and actions the same way.

### Exposure and authentication

- The public gallery and its PR and issue previews: S3 static hosting,
  read-only and unauthenticated by design.
- Spec pages at `pages.home.bstjohn.net`: behind Authentik, LAN and tailnet
  only (Authentik sign-in, or a Claws session's read token), per fleet-infra
  `docs/pages.md`.
- The public GitHub mirror: updated by a manual push by the maintainer.
- The gallery page loads the Plausible-format analytics script from
  `a.bstjohn.net` and posts pageview events there; production-infra's
  first-party `analytics-collector` receives them.
- `index.html` and `embed.html` load the Grafana Faro RUM SDK same-origin
  from `vendor/faro/<version>/` and post Web Vitals and JS errors to
  `https://a.bstjohn.net/rum/3d-models/collect` with the public app
  key `rum-3d-models`, which is an identifier, not a secret. Faro runs without
  session tracking, user, cookies or storage ids, and drops the page URL's
  query and fragment. It loads only on the live gallery, never in previews
  or standalone viewers.
- Nothing runs in a cluster, so there is no ingress or network policy in
  fleet-infra or production-infra.
- Two deploy roles, with their trust and permission policies, are declared in
  aws-account `tier2/3d-models.tf`. Both are denied OIDC-anchor writes and
  bucket-configuration writes on the website bucket.
  - `github-actions-3d-models` (production, assumed by `main` runs) can put
    and delete objects under `www.bstjohn.net/3d-models/*` and list that
    prefix. It trusts only
    `repo:St-John-Software/3d-models:ref:refs/heads/main`, so PR and other
    branch runs cannot assume it or write the production site, even if they
    edit a workflow.
  - `github-actions-3d-models-preview` (PR, issue-preview, non-`main`
    heavy-render and preview-cleanup runs) can put, delete and list only under
    `3d-models/pr-preview/`, `3d-models/issue-preview/` and
    `3d-models/render-cache-pr/`. It trusts any branch and `pull_request`.

### Known gaps

1. Accepted: the analytics script from `a.bstjohn.net` loads
   cross-origin without SRI. It is first-party and self-hosted, and its
   content changes with collector upgrades.
2. Accepted: the CI toolchain, from both locked package sets (`nixpkgs` and
   the commit-pinned `nixpkgs-openscad` that supplies OpenSCAD and mesa), is
   not vulnerability-scanned, and the OpenSCAD set gets no automated updates.
   It runs only in ephemeral job containers on repo-authored SCAD and is not
   shipped.
3. Accepted: openscad-wasm 2022.03.20 is not vulnerability-scanned: no OSV/GHSA
   ecosystem indexes it and it is upstream's latest release; it runs in a Web
   Worker's WASM sandbox on repo-authored SCAD with number/boolean parameters
   only.
4. Accepted: any same-repo branch or PR run can overwrite or delete other
   previews, and can plant an STL in `render-cache-pr/` that other preview
   builds then read. Only collaborators can push same-repo branches, `main`
   never reads that prefix, and the preview role cannot write the production
   site or `render-cache/`.
