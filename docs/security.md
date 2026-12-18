# Security policy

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
  `nixpkgs-openscad` sets (CI-only; accepted gap 4);
- openscad-wasm `2022.03.20`, pinned in `scripts/fetch_openscad_wasm.py`
  (accepted gap 5).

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

- `vars.AWS_ROLE_ARN`: the role ARN (a non-secret Actions variable declared in
  fleet-infra SOPS), assumed through Forgejo OIDC with
  `configure-aws-credentials` in `build.yml`, `render-heavy.yml` and
  `pr-preview-cleanup.yml`. There are no long-lived AWS keys.
- Org-level `PAGES_S3_ACCESS_KEY_ID` / `PAGES_S3_SECRET_ACCESS_KEY`: Garage keys
  used by `pages.yml` and `pr-preview-cleanup.yml`.
- `secrets.GITHUB_TOKEN`: Forgejo's automatic job token, used for PR comments
  and the gallery commit (`build.yml`, `pages.yml`).
- The gitignored local `.mcp-claws.json` holds `HOME_ASSISTANT_TOKEN` and
  `CLAWS_MCP_AUTH_TOKEN`. The public snapshot uses a tracked-files-only manifest
  and a secret-pattern denylist, which keep these out of the mirror.
- `claws.json` `issueFiler.tokenSha256` is a hash only.

Rule for new changes: never commit credentials, Wi-Fi passwords or API keys in
SCAD, `meta.json` or scripts.

### Supply chain

- Remote actions are pinned to full commit SHAs with `# vX.Y.Z` comments
  (`actions/checkout` v7.0.1, `aws-actions/configure-aws-credentials` v6.3.2).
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
  only, per fleet-infra `docs/pages.md`.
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
- The deploy role's trust policy is in bstjohn-blog
  `tofu/3d-models-deploy-role.tf`.

### Known gaps

1. Accepted: the deploy role trusts `repo:St-John-Software/3d-models:ref:refs/heads/*`
   and `:pull_request`, so a same-repo PR run can write to the production
   bucket. Previews need it, only collaborators can push same-repo branches, and
   fork PRs get no secrets.
2. Accepted: the role's permission policies are console-owned and deliberately
   unmanaged in bstjohn-blog tofu; only the trust policy is reviewed IaC.
3. Accepted: the analytics script from `a.bstjohn.net` loads
   cross-origin without SRI. It is first-party and self-hosted, and its
   content changes with collector upgrades.
4. Accepted: the CI toolchain, from both locked package sets (`nixpkgs` and
   the commit-pinned `nixpkgs-openscad` that supplies OpenSCAD and mesa), is
   not vulnerability-scanned, and the OpenSCAD set gets no automated updates.
   It runs only in ephemeral job containers on repo-authored SCAD and is not
   shipped.
5. Accepted: openscad-wasm 2022.03.20 is not vulnerability-scanned: no OSV/GHSA
   ecosystem indexes it and it is upstream's latest release; it runs in a Web
   Worker's WASM sandbox on repo-authored SCAD with number/boolean parameters
   only.
