# CI/dev environment for 3d-models.
#
# CI runs on Forgejo Actions (.forgejo/workflows/build.yml) on the org's
# self-hosted runners: in-cluster dind pods whose fresh job containers
# provide almost nothing beyond `nix`, `git` and docker. Every tool a
# workflow shells out to comes from THIS file, entered via `nix develop` —
# that is what keeps repos with conflicting toolchains able to share the
# same runner machines: each repo's dependencies live in the nix store keyed
# by hash, isolated by construction, instead of being installed on the
# runner.
#
# So: if CI needs a new tool, add it to the matching devShell below. Never
# `sudo apt-get install` (NixOS runners have no apt or sudo), never
# `actions/setup-node`/`actions/setup-python` (their prebuilt tarballs
# hardcode FHS paths and their tool manifests match against an Ubuntu
# release), never ask for the tool to be added to the runner's own package
# set.
{
  description = "3d-models — dev and CI toolchain";

  # nixpkgs-unstable: the same channel the runner hosts are built from.
  # The pin here is independent — flake.lock in this repo decides what CI
  # actually gets, and Renovate's lock-file maintenance moves it weekly.
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  # OpenSCAD (and the mesa it loads) come from their own nixpkgs, pinned to a
  # fixed commit in the URL so lock maintenance cannot move it and
  # renovate.json disables Renovate for it. An OpenSCAD bump invalidates the
  # render cache and triggers a full (slow) re-render, so it is a deliberate
  # PR of its own: change the rev below, re-lock (`nix flake lock`), update
  # .openscad-version to the new `openscad --version` line, and expect the
  # full re-render (heavy renders may defer to render-heavy.yml).
  inputs.nixpkgs-openscad.url = "github:NixOS/nixpkgs/e126e9e73c335158ff8279ac14d5f4afec153716";

  outputs = { self, nixpkgs, nixpkgs-openscad }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems
        (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs:
        let
          # admesh is not in nixpkgs. Build it from the release tarball —
          # NOT the git tag, which ships no generated ./configure.
          admesh = pkgs.stdenv.mkDerivation (finalAttrs: {
            pname = "admesh";
            version = "0.98.5";
            src = pkgs.fetchurl {
              url = "https://github.com/admesh/admesh/releases/download/v${finalAttrs.version}/admesh-${finalAttrs.version}.tar.gz";
              hash = "sha256-DXmUv6WHxOlYsqx8fS+5DftsVGPTJROtoWnPcQpDhTU=";
            };
          });

          openscadPkgs = nixpkgs-openscad.legacyPackages.${pkgs.stdenv.hostPlatform.system};

          # Headless OpenSCAD: plain `openscad` is GLX-only and renders
          # 0-byte PNGs on the display-less runners (the old Xvfb + NVIDIA
          # EGL-pinning workarounds in build.yml existed for exactly this).
          # Wrap it to force the EGL/llvmpipe software path so PNG export
          # works with no X server at all. symlinkJoin keeps the wrapper
          # cheap — openscad itself comes straight from the binary cache.
          # Everything here, mesa included, comes from the pinned
          # nixpkgs-openscad set so the mesa it loads shares OpenSCAD's
          # libGL/glibc closure and the wrapper never changes on a lock bump.
          openscadHeadless = openscadPkgs.symlinkJoin {
            name = "openscad-headless";
            paths = [ openscadPkgs.openscad-unstable ];
            nativeBuildInputs = [ openscadPkgs.makeWrapper ];
            postBuild = ''
              test -e ${openscadPkgs.mesa}/share/glvnd/egl_vendor.d/50_mesa.json
              test -d ${openscadPkgs.mesa}/lib/dri
              wrapProgram $out/bin/openscad \
                --set LIBGL_ALWAYS_SOFTWARE true \
                --set LIBGL_DRIVERS_PATH ${openscadPkgs.mesa}/lib/dri \
                --set __EGL_VENDOR_LIBRARY_FILENAMES ${openscadPkgs.mesa}/share/glvnd/egl_vendor.d/50_mesa.json \
                --prefix LD_LIBRARY_PATH : ${openscadPkgs.mesa}/lib \
                --set-default QT_QPA_PLATFORM offscreen \
                --unset DISPLAY
            '';
          };
        in
        {
          # Everything build.yml shells out to. mkShell's stdenv already
          # puts a C compiler, make, and the usual coreutils/grep/sed/awk/
          # find on PATH; git is runner-baseline. The Forgejo job container
          # has no systemd-run, so capped-openscad.sh falls back to
          # `ulimit -v` + `timeout` there.
          default = pkgs.mkShell {
            packages = [
              openscadHeadless
              admesh
            ] ++ (with pkgs; [
              # python3 plus every third-party module build.yml's inline
              # python and scripts/*.py import. These used to be pip-installed
              # from unpinned PyPI ranges into throwaway venvs on the runner
              # that holds the deploy AWS role and a write-scoped
              # GITHUB_TOKEN (issue #423). Taking them from nixpkgs makes
              # flake.lock the pin — hash-verified like every other CI tool.
              (python3.withPackages (ps: with ps; [
                jsonschema # meta.json / *.parameters.json schema validation
                trimesh # scripts/check_interference.py boolean intersection
                manifold3d # trimesh's boolean engine
                numpy # trimesh dep; imported directly by test_check_interference
                networkx # trimesh graph/repair optional backend
                scipy # trimesh graph/repair optional backend
                pillow # scripts/image_metadata.py (+ tests, CI-enforced); fetch_terrain_heightmap.py PNG decode
                requests # scripts/fetch_terrain_heightmap.py tile fetch
                pytest # AGENTS.md / .agents/issue-implementer.md documented `python3 -m pytest scripts/`
              ]))
              nodejs_22 # WASM customizer smoke tests (scripts/*.mjs)
              imagemagick # montage/convert/identify for og-hero.png
              zip # per-project STL + source bundles (build.yml)
              qrencode
              awscli2 # S3 deploy + PR previews
              curl # build.yml dispatches render-heavy.yml through the Forgejo API
            ]);

            # ImageMagick on NixOS has no distro type.xml, so fonts resolve
            # through fontconfig. Pin fontconfig to a font set this flake
            # owns so `-font Liberation-Sans` (og-hero, issue #352) works
            # identically on every runner.
            FONTCONFIG_FILE = pkgs.makeFontsConf {
              fontDirectories = [ pkgs.liberation_ttf ];
            };
          };

          # Used by pages.yml. Deliberately omits OpenSCAD so an uncached
          # OpenSCAD build after a deliberate OpenSCAD bump cannot stall
          # spec pages.
          pages = pkgs.mkShell {
            packages = with pkgs; [
              python3
              nodejs_22
              awscli2
            ];
          };

          # Operator-run photogrammetry pipeline (scripts/scan_pipeline.py).
          # NOT used by CI — same spirit as scripts/render_view.py. CPU-only:
          # colmap here has no CUDA (nixpkgs' colmapWithCuda is not in the
          # binary cache), so dense reconstruction goes through OpenMVS.
          scan = pkgs.mkShell {
            packages = with pkgs; [
              colmap
              openmvs
              ffmpeg
              (python3.withPackages (ps: with ps; [
                numpy
                opencv4
                rembg
                trimesh
                manifold3d # trimesh boolean engine for scan_reference.py's slab-hull union
                scipy
                networkx
                pillow
                pillow-heif # HEIC stills -> JPEG in scan_frames.prepare_stills
              ]))
            ];
          };
        });
    };
}
