"""Unit tests for scripts/generate_share_pages.py.

ImageMagick is mocked: these tests cover the page content, escaping, the
og-hero fallback and the deferred failure file, not the real card render
(CI's build.yml run proves that).
"""

import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

import generate_share_pages as gsp
from oembed_helpers import BASE_URL, project_display_name, slugify

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PNG_MAGIC = b'\x89PNG\r\n\x1a\n'


def _fake_magick(args, **kwargs):
    """Stand-in for subprocess.run: answer the probe, write a PNG card."""
    if args[-1] == 'info:':
        return subprocess.CompletedProcess(args, 0, stdout='srgb(26,26,46)', stderr='')
    out = args[-1]
    assert out.startswith('png:')
    with open(out[4:], 'wb') as f:
        f.write(PNG_MAGIC + b'rest')
    return subprocess.CompletedProcess(args, 0, stdout='', stderr='')


class _InTempTree(unittest.TestCase):
    """Run main() inside a temporary checkout-shaped directory."""

    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        os.chdir(self._tmp.name)
        os.makedirs('site')
        os.makedirs('toothbrush')
        os.makedirs('power-workshop')
        with open('site/.scad-map', 'w') as f:
            f.write('toothbrush-assembly.stl\ttoothbrush\ttoothbrush/toothbrush-assembly.scad\n')
            f.write('drill_bit.stl\tpower-workshop\tpower-workshop/drill_bit.scad\n')
        with open('toothbrush/meta.json', 'w') as f:
            json.dump({'description': 'Holder <for> "brushes" & paste'}, f)
        with open('site/toothbrush-assembly.png', 'wb') as f:
            f.write(PNG_MAGIC)

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def run_main(self, side_effect=_fake_magick):
        with mock.patch.object(gsp.subprocess, 'run', side_effect=side_effect), \
             mock.patch.object(gsp, 'im_command', return_value=['magick']):
            self.assertEqual(gsp.main(), 0)

    def page(self, project, model):
        with open(f'site/share/{project}/{model}.html', encoding='utf-8') as f:
            return f.read()


class PageContentTests(_InTempTree):
    def test_tags_and_urls(self):
        self.run_main()
        page = self.page('toothbrush', 'toothbrush-assembly')
        url = f'{BASE_URL}/share/toothbrush/toothbrush-assembly.html'
        card = f'{BASE_URL}/share/toothbrush/toothbrush-assembly.png'
        self.assertIn('<title>Toothbrush Assembly – Toothbrush</title>', page)
        self.assertIn(f'<meta property="og:url" content="{url}">', page)
        self.assertIn(f'<meta property="og:image" content="{card}">', page)
        self.assertIn(f'<meta name="twitter:image" content="{card}">', page)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', page)
        self.assertIn('<meta property="og:image:width" content="1200">', page)
        self.assertIn('<meta property="og:image:height" content="630">', page)
        self.assertIn('og:image:alt', page)
        self.assertIn('og:site_name', page)
        self.assertIn('<a href="../../#toothbrush/toothbrush-assembly">', page)
        self.assertIn('"toothbrush/toothbrush-assembly"', page)
        self.assertIn("location.replace('../../#'", page)
        self.assertTrue(os.path.isfile('site/share/toothbrush/toothbrush-assembly.png'))

    def test_description_is_escaped(self):
        self.run_main()
        page = self.page('toothbrush', 'toothbrush-assembly')
        self.assertIn('Holder &lt;for&gt; &quot;brushes&quot; &amp; paste', page)
        self.assertNotIn('<for>', page)

    def test_fallback_description(self):
        self.run_main()
        page = self.page('power-workshop', 'drill-bit')
        self.assertIn('3D printable drill bit', page)

    def test_noindex_no_canonical_no_analytics(self):
        self.run_main()
        page = self.page('toothbrush', 'toothbrush-assembly')
        self.assertIn('<meta name="robots" content="noindex, follow">', page)
        self.assertNotIn('rel="canonical"', page)
        self.assertNotIn('<script src', page)
        self.assertNotIn('a.bstjohn.net', page)
        self.assertNotIn('faro', page.lower())
        self.assertNotIn('<link', page)

    def test_no_failures_recorded_on_success(self):
        self.run_main()
        with open('.share-failures') as f:
            self.assertEqual(f.read(), '')


class FallbackTests(_InTempTree):
    def test_missing_thumbnail_uses_og_hero(self):
        self.run_main()
        page = self.page('power-workshop', 'drill-bit')
        self.assertIn(f'content="{BASE_URL}/og-hero.png"', page)
        self.assertFalse(os.path.exists('site/share/power-workshop/drill-bit.png'))

    def test_failed_card_uses_og_hero_and_is_not_a_failure(self):
        def failing(args, **kwargs):
            return subprocess.CompletedProcess(args, 1, stdout='', stderr='boom')
        self.run_main(failing)
        page = self.page('toothbrush', 'toothbrush-assembly')
        self.assertIn(f'content="{BASE_URL}/og-hero.png"', page)
        self.assertFalse(os.path.exists('site/share/toothbrush/toothbrush-assembly.png'))
        with open('.share-failures') as f:
            self.assertEqual(f.read(), '')

    def test_bad_probe_output_falls_back_to_dark_colour(self):
        calls = []

        def spy(args, **kwargs):
            calls.append(args)
            if args[-1] == 'info:':
                return subprocess.CompletedProcess(args, 0, stdout='-evil arg', stderr='')
            return _fake_magick(args, **kwargs)
        self.run_main(spy)
        card_call = next(a for a in calls if a[-1].startswith('png:'))
        self.assertEqual(card_call[card_call.index('-background') + 1], '#1a1a2e')
        self.assertIn('-font', card_call)
        self.assertEqual(card_call[card_call.index('-extent') + 1], '1200x630')

    def test_unwritable_page_is_recorded(self):
        real_open = open

        def flaky_open(path, *args, **kwargs):
            if str(path).endswith('drill-bit.html'):
                raise OSError('disk full')
            return real_open(path, *args, **kwargs)
        with mock.patch('builtins.open', side_effect=flaky_open):
            self.run_main()
        with open('.share-failures') as f:
            self.assertIn('site/share/power-workshop/drill-bit.html', f.read())

    def test_missing_scad_map_is_recorded(self):
        os.remove('site/.scad-map')
        self.run_main()
        with open('.share-failures') as f:
            self.assertIn('site/.scad-map', f.read())


class SlugParityTests(unittest.TestCase):
    """The viewer slugs the project display name; the build slugs the
    directory. They must agree, or a shared link would 404."""

    def test_real_project_share_path(self):
        path = os.path.join(REPO_ROOT, 'power-workshop')
        self.assertTrue(os.path.isdir(path))
        self.assertEqual(
            slugify(project_display_name('power-workshop')),
            slugify('power-workshop'),
        )

    def test_every_project_dir_matches_its_display_slug(self):
        for entry in sorted(os.listdir(REPO_ROOT)):
            if os.path.isfile(os.path.join(REPO_ROOT, entry, 'meta.json')):
                with self.subTest(project=entry):
                    self.assertEqual(slugify(project_display_name(entry)), slugify(entry))


if __name__ == '__main__':
    unittest.main()
