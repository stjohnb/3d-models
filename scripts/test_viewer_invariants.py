"""Text-level invariant tests for the web viewers.

These guard the contracts CI and the docs depend on but which nothing else
can check statically:

* the build-time placeholder markers CI string-replaces in ``index.html``
* the ``__HASH_ROUTING_*`` markers ``test_hash_routing.mjs`` slices between
* the ``slugify()`` / ``PUBLIC_REPO`` copies that must stay textually
  identical across viewers (see AGENTS.md)
* the "no ``innerHTML`` for user data" XSS convention

Run with: python3 -m unittest test_viewer_invariants
"""

import json
import pathlib
import re
import unittest

from faro_assets import SCRIPT_SRC as FARO_SCRIPT_SRC
from threejs_assets import IMPORTMAP_PREFIX, THREEJS_ASSETS

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX_HTML = REPO_ROOT / "index.html"
EMBED_HTML = REPO_ROOT / "embed.html"
STANDALONE_PY = REPO_ROOT / "scripts" / "generate-standalone.py"

VIEWERS = (INDEX_HTML, EMBED_HTML)
# Every place a WebGL render loop is written — the two viewers plus the
# standalone generator's HTML_TEMPLATE.
RENDER_SOURCES = (INDEX_HTML, EMBED_HTML, STANDALONE_PY)


def read(path):
    return path.read_text(encoding="utf-8")


class BuildMarkerTests(unittest.TestCase):
    """CI does a literal string replacement for each of these exactly once."""

    def test_build_markers(self):
        html = read(INDEX_HTML)
        for marker in (
            "__BUILD_HASH__",
            "<!-- __STRUCTURED_DATA__ -->",
            "<!-- __OEMBED_LINKS__ -->",
        ):
            self.assertEqual(
                html.count(marker),
                1,
                f"index.html must contain exactly one {marker!r}",
            )

    def test_hash_routing_markers(self):
        html = read(INDEX_HTML)
        for marker in ("__HASH_ROUTING_START__", "__HASH_ROUTING_END__"):
            self.assertEqual(
                html.count(marker),
                1,
                f"index.html must contain exactly one {marker!r} "
                "(scripts/test_hash_routing.mjs slices between them)",
            )
        self.assertLess(
            html.index("__HASH_ROUTING_START__"),
            html.index("__HASH_ROUTING_END__"),
            "__HASH_ROUTING_START__ must precede __HASH_ROUTING_END__",
        )

    def test_hash_history_markers(self):
        """Route changes push history entries so Back/Forward work (#383)."""
        html = read(INDEX_HTML)
        for marker in ("__HASH_WRITE_START__", "__HASH_WRITE_END__"):
            self.assertEqual(
                html.count(marker),
                1,
                f"index.html must contain exactly one {marker!r} "
                "(scripts/test_hash_history.mjs slices between them)",
            )
        self.assertLess(
            html.index("__HASH_WRITE_START__"),
            html.index("__HASH_WRITE_END__"),
            "__HASH_WRITE_START__ must precede __HASH_WRITE_END__",
        )
        self.assertIn(
            "history.pushState(",
            html,
            "route changes must push a history entry, not just replace (#383)",
        )
        self.assertNotIn(
            "window.addEventListener('popstate'",
            html,
            "a popstate listener alongside hashchange would double-apply routes",
        )


class ShareButtonTests(unittest.TestCase):
    """The Share button shares the generated per-model share page."""

    def test_share_url_markers(self):
        html = read(INDEX_HTML)
        for marker in ("__SHARE_URL_START__", "__SHARE_URL_END__"):
            self.assertEqual(
                html.count(marker),
                1,
                f"index.html must contain exactly one {marker!r} "
                "(scripts/test_share_url.mjs slices between them)",
            )
        self.assertLess(
            html.index("__SHARE_URL_START__"),
            html.index("__SHARE_URL_END__"),
        )

    def test_share_button_in_stage_toolbar(self):
        html = read(INDEX_HTML)
        toolbar = html[html.index('<div class="stage-toolbar">'):]
        toolbar = toolbar[:toolbar.index("</div>")]
        self.assertIn('<button id="share-btn" class="layout-btn" type="button">Share</button>', toolbar)
        self.assertLess(toolbar.index('id="add-mode"'), toolbar.index('id="share-btn"'))

    def test_share_never_writes_the_address_bar(self):
        html = read(INDEX_HTML)
        start = html.index("async function shareCurrentView()")
        body = html[start:html.index("shareBtn.addEventListener", start)]
        for token in ("updateHash(", "pushState(", "replaceState(", "location.hash ="):
            self.assertNotIn(token, body)


class MobileSidebarTests(unittest.TestCase):
    """The closed phone drawer must leave nothing visible on screen."""

    def test_mobile_sidebar_fully_hidden_when_closed(self):
        html = read(INDEX_HTML)
        start = html.index("@media (max-width: 900px)")
        block = html[start:html.index("@media (prefers-reduced-motion", start)]
        closed = re.search(r"\n\s*#sidebar \{([^}]*)\}", block).group(1)
        self.assertIn("visibility: hidden", closed)
        self.assertNotIn("box-shadow", closed)
        self.assertEqual(block.count("box-shadow: 4px 0 16px"), 1)
        opened = re.search(r"body\.sidebar-open #sidebar \{([^}]*)\}", block).group(1)
        self.assertIn("box-shadow", opened)
        noanim = re.search(r"body\.sidebar-no-anim #sidebar \{([^}]*)\}", block).group(1)
        self.assertIn("transition: none", noanim)
        self.assertRegex(
            html, r"mobileMq = window\.matchMedia\('\(max-width: 900px\)'\)"
        )
        self.assertIn("mobileMq.addEventListener('change'", html)


class LandingPageTests(unittest.TestCase):
    """Issue #345: index.html opens on a gallery of every project."""

    def test_landing_order_markers(self):
        html = read(INDEX_HTML)
        for marker in ("__LANDING_ORDER_START__", "__LANDING_ORDER_END__"):
            self.assertEqual(
                html.count(marker),
                1,
                f"index.html must contain exactly one {marker!r} "
                "(scripts/test_landing_order.mjs slices between them)",
            )
        self.assertLess(
            html.index("__LANDING_ORDER_START__"),
            html.index("__LANDING_ORDER_END__"),
            "__LANDING_ORDER_START__ must precede __LANDING_ORDER_END__",
        )

    def test_landing_markup_and_builder(self):
        html = read(INDEX_HTML)
        for token in (
            'id="landing"',
            'id="home-btn"',
            "function buildLanding(",
            "landing-desc-toggle",
            "is-collapsed",
            "function syncDescToggles(",
            "project.hero",
        ):
            self.assertIn(
                token,
                html,
                f"index.html must contain {token!r} for the landing gallery",
            )


class CopiedInvariantTests(unittest.TestCase):
    """Functions duplicated across viewers must stay textually identical."""

    SLUGIFY_BODY = (
        r"return str.replace(/\.stl$/i, '')"
        r".replace(/[_\s]+/g, '-').toLowerCase();"
    )
    PUBLIC_REPO_LINE = (
        "const PUBLIC_REPO = 'https://github.com/stjohnb/3d-models';"
    )

    def test_slugify_parity(self):
        for path in VIEWERS:
            self.assertIn(
                self.SLUGIFY_BODY,
                read(path),
                f"{path.name} must contain the canonical slugify() body",
            )

    def test_public_repo_parity(self):
        for path in VIEWERS:
            self.assertIn(
                self.PUBLIC_REPO_LINE,
                read(path),
                f"{path.name} must declare PUBLIC_REPO identically",
            )

    def test_composite_part_name_filter_parity(self):
        needle = r"/^[A-Za-z0-9._ -]+\.stl$/.test(p.stl)"
        for path in VIEWERS:
            html = read(path)
            self.assertEqual(
                html.count(needle),
                1,
                f"{path.name} must re-validate composite part stl basenames exactly once (issue #505)",
            )


class ThreeJsVendorTests(unittest.TestCase):
    """Three.js must load same-origin from the staged vendor tree (issue #403)."""

    IMPORTMAP_RE = re.compile(
        r'<script type="importmap">(.*?)</script>', re.DOTALL
    )

    def test_no_cdn_script_sources(self):
        for path in VIEWERS:
            html = read(path)
            for host in ("cdn.jsdelivr.net", "unpkg.com"):
                self.assertNotIn(
                    host,
                    html,
                    f"{path.name} must not load third-party JS from {host}",
                )

    def test_importmap_points_at_vendored_three(self):
        expected = (
            f'"three": "{IMPORTMAP_PREFIX}{THREEJS_ASSETS["three"]["path"]}"',
            f'"three/addons/": "{IMPORTMAP_PREFIX}addons/"',
        )
        for path in VIEWERS:
            html = read(path)
            for entry in expected:
                self.assertIn(
                    entry,
                    html,
                    f"{path.name} import map must contain {entry}",
                )

    def test_importmaps_are_identical(self):
        maps = []
        for path in VIEWERS:
            match = self.IMPORTMAP_RE.search(read(path))
            self.assertIsNotNone(match, f"{path.name} must declare an import map")
            maps.append(json.loads(match.group(1)))
        self.assertEqual(
            maps[0], maps[1], "index.html and embed.html import maps must match"
        )


class FaroRumTests(unittest.TestCase):
    """Faro RUM loads same-origin from the pinned vendor path, privacy-safe."""

    BLOCK_RE = re.compile(r"<script data-faro-src=\"([^\"]+)\">(.*?)</script>", re.DOTALL)

    def blocks(self):
        found = []
        for path in VIEWERS:
            matches = self.BLOCK_RE.findall(read(path))
            self.assertEqual(len(matches), 1, f"{path.name} must load Faro exactly once")
            found.append(matches[0])
        return found

    def test_src_matches_pinned_vendor_path(self):
        for src, _body in self.blocks():
            self.assertEqual(src, FARO_SCRIPT_SRC)

    def test_blocks_are_identical(self):
        a, b = self.blocks()
        self.assertEqual(a, b, "index.html and embed.html Faro blocks must match")

    def test_init_settings(self):
        _src, body = self.blocks()[0]
        for needle in (
            "url: 'https://a.bstjohn.net/rum/3d-models/collect'",
            "apiKey: 'rum-3d-models'",
            "app: { name: '3d-models' }",
            "sessionTracking: { enabled: false }",
            "split(/[?#]/)[0]",
            "-preview\\/",
        ):
            self.assertIn(needle, body)
        for forbidden in ("setUser", "getWebInstrumentations", "Performance", "Tracing"):
            self.assertNotIn(forbidden, body)

    def test_standalone_never_loads_faro(self):
        text = read(STANDALONE_PY)
        self.assertNotIn("faro", text.lower())


class XssConventionTests(unittest.TestCase):
    """`innerHTML` may only carry static markup, never model-derived data."""

    # Matches `innerHTML = `...`` (a template literal, possibly multi-line).
    TEMPLATE_ASSIGNMENT = re.compile(r"innerHTML\s*=\s*`([^`]*)`", re.DOTALL)
    # Matches an interpolation like ${TOUCH_ICON_ROTATE}
    INTERPOLATION = re.compile(r"\$\{([^}]*)\}")
    # Only SCREAMING_SNAKE_CASE constants (static SVG icon literals) allowed.
    STATIC_CONST = re.compile(r"^[A-Z][A-Z0-9_]*$")

    def test_no_interpolated_innerhtml(self):
        for path in VIEWERS:
            html = read(path)
            for template in self.TEMPLATE_ASSIGNMENT.findall(html):
                for expr in self.INTERPOLATION.findall(template):
                    self.assertRegex(
                        expr.strip(),
                        self.STATIC_CONST,
                        f"{path.name}: innerHTML interpolates {expr!r}; use "
                        "createElement/textContent for anything but a static "
                        "icon constant",
                    )


class ViewerChromeTests(unittest.TestCase):
    """Issue #337: one controls row, Orbit-only, collapsed disclosures."""

    def test_no_control_mode_switcher(self):
        for path in VIEWERS:
            html = read(path)
            for token in ("TrackballControls", "ArcballControls",
                          'id="mode-orbit"', "mode-btn"):
                self.assertNotIn(token, html, f"{path.name} still references {token}")

    def test_index_has_single_controls_row(self):
        html = read(INDEX_HTML)
        self.assertIn("pane-controls-row", html)
        self.assertNotIn("cross-section-row", html)
        self.assertNotIn("view-controls-row", html)

    def test_index_disclosures_start_closed(self):
        html = read(INDEX_HTML)
        self.assertNotIn("det.open = true", html)


class ViewerRotationTests(unittest.TestCase):
    """Issue #382 — the Z-up -> Y-up conversion is universal, not opt-in."""

    def test_no_viewer_rotate_x_flag(self):
        for path in RENDER_SOURCES:
            text = read(path)
            for token in ("viewer_rotate_x", "viewerRotateX", "VIEWER_ROTATE_X"):
                self.assertNotIn(
                    token,
                    text,
                    f"{path.name} still references {token}; the rotation is "
                    "unconditional and the meta.json flag is gone",
                )

    def test_rotation_is_unconditional(self):
        for path in RENDER_SOURCES:
            lines = [
                line for line in read(path).splitlines()
                if "rotateX(-Math.PI / 2)" in line
            ]
            self.assertTrue(
                lines,
                f"{path.name} must apply rotateX(-Math.PI / 2) — OpenSCAD "
                "exports Z-up and the viewers are Y-up",
            )
            for line in lines:
                self.assertFalse(
                    line.strip().startswith("if ("),
                    f"{path.name} guards the Z-up -> Y-up rotation with a "
                    f"condition ({line.strip()!r}); every mesh gets it",
                )


class RenderBudgetTests(unittest.TestCase):
    """Issue #341 — the viewers must render on demand, not every frame."""

    def test_pixel_ratio_capped(self):
        for path in RENDER_SOURCES:
            text = read(path)
            self.assertNotIn(
                "setPixelRatio(window.devicePixelRatio)",
                text,
                f"{path.name} uses the raw device pixel ratio; cap it with "
                "MAX_PIXEL_RATIO so Retina displays don't pay 4x fragment cost",
            )
            self.assertIn(
                "MAX_PIXEL_RATIO",
                text,
                f"{path.name} must declare and apply MAX_PIXEL_RATIO",
            )

    def test_low_power_gpu_hint(self):
        for path in RENDER_SOURCES:
            self.assertIn(
                "powerPreference: 'low-power'",
                read(path),
                f"{path.name} must hint the integrated GPU — a discrete GPU is "
                "the biggest thermal lever on a dual-GPU laptop",
            )

    def test_on_demand_render_loop(self):
        for path in RENDER_SOURCES:
            text = read(path)
            for token in ("needsRender", "function invalidate("):
                self.assertIn(
                    token,
                    text,
                    f"{path.name} must render on demand via {token!r}",
                )

    def test_resize_observer(self):
        for path in RENDER_SOURCES:
            text = read(path)
            self.assertIn(
                "new ResizeObserver(",
                text,
                f"{path.name} must observe canvas size instead of polling "
                "clientWidth every frame",
            )
            self.assertIsNone(
                re.search(r"requestAnimationFrame\(animate\);\s*\n\s*resize\(\);", text),
                f"{path.name} still calls resize() from the animation loop, "
                "which forces a layout flush every frame",
            )


class EdgeLineTests(unittest.TestCase):
    """Crease outlines make shallow relief readable (docs/web-viewer.md "Edge Lines")."""

    TOKENS = (
        "new THREE.EdgesGeometry(",
        "const EDGE_THRESHOLD_DEG = 30;",
        "const EDGE_MAX_TRIANGLES = 250000;",
        "function edgeColorFor(",
        "polygonOffset: true",
    )

    @staticmethod
    def _source(path):
        text = read(path)
        if path == STANDALONE_PY:
            # HTML_TEMPLATE is a str.format template: un-double its braces.
            text = text.replace("{{", "{").replace("}}", "}")
        return text

    @staticmethod
    def _edge_block(text):
        start = text.index("    const EDGE_THRESHOLD_DEG = 30;")
        end = text.index("return new THREE.LineSegments(", start)
        return text[start:end]

    def test_edge_lines_present(self):
        for path in RENDER_SOURCES:
            text = self._source(path)
            for token in self.TOKENS:
                self.assertIn(token, text, f"{path.name} must contain {token!r}")

    def test_edge_block_parity(self):
        blocks = {path.name: self._edge_block(self._source(path)) for path in RENDER_SOURCES}
        canonical = blocks[INDEX_HTML.name]
        self.assertIn("function edgeColorFor(", canonical)
        self.assertIn("function makeEdgeLines(", canonical)
        for name, block in blocks.items():
            self.assertEqual(
                block,
                canonical,
                f"{name}'s edge-line helpers differ from index.html's; keep them identical",
            )

    def test_every_phong_material_has_polygon_offset(self):
        for path in RENDER_SOURCES:
            text = self._source(path)
            phong = text.count("new THREE.MeshPhongMaterial(")
            self.assertGreater(phong, 0, f"{path.name} has no MeshPhongMaterial")
            self.assertEqual(
                text.count("polygonOffset: true"),
                phong,
                f"{path.name}: every MeshPhongMaterial needs polygonOffset so "
                "crease outlines draw without z-fighting",
            )


if __name__ == "__main__":
    unittest.main()
