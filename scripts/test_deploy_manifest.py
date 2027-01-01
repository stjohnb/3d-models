"""Tests for deploy_manifest.

Run with: python3 -m unittest test_deploy_manifest
"""

import contextlib
import hashlib
import io
import os
import pathlib
import tempfile
import unittest

import deploy_manifest
from deploy_manifest import UNCHANGED_MTIME

BUILD_MTIME = 1_800_000_000


class DeployManifestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.site = self.root / "site"
        self.site.mkdir()
        self.previous = self.root / "previous"
        self.output = self.root / "output"

    def build(self, name, content):
        """Write a site file the way a fresh build does: with a new mtime."""
        path = self.site / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        os.utime(path, (BUILD_MTIME, BUILD_MTIME))

    def run_script(self, *extra):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = deploy_manifest.main([str(self.site), str(self.output), *extra])
        self.assertEqual(code, 0)
        return out.getvalue()

    def deploy_then_rebuild(self, files):
        """Record a finished deploy of files, then rebuild them unchanged."""
        for name, content in files.items():
            self.build(name, content)
        self.run_script()
        self.output.rename(self.previous)
        for name, content in files.items():
            self.build(name, content)

    def mtime(self, name):
        return (self.site / name).stat().st_mtime

    def test_manifest_is_sorted_hash_and_relative_path(self):
        self.build("index.html", b"page")
        self.build("sources/a/b.scad", b"cube(1);")
        self.run_script()
        expected = sorted([
            f"{hashlib.sha256(b'page').hexdigest()}  index.html",
            f"{hashlib.sha256(b'cube(1);').hexdigest()}  sources/a/b.scad",
        ])
        self.assertEqual(self.output.read_text().splitlines(), expected)

    def test_unchanged_file_gets_the_old_time(self):
        self.deploy_then_rebuild({"a.stl": b"solid"})
        out = self.run_script("--previous", str(self.previous))
        self.assertEqual(self.mtime("a.stl"), UNCHANGED_MTIME)
        self.assertEqual(out, "Deploy manifest: 1 files, 1 unchanged, 0 to upload\n")

    def test_same_size_change_keeps_its_new_time(self):
        self.deploy_then_rebuild({"a.stl": b"solid", "b.stl": b"other"})
        self.build("a.stl", b"SOLID")
        out = self.run_script("--previous", str(self.previous))
        self.assertEqual(self.mtime("a.stl"), BUILD_MTIME)
        self.assertEqual(self.mtime("b.stl"), UNCHANGED_MTIME)
        self.assertEqual(out, "Deploy manifest: 2 files, 1 unchanged, 1 to upload\n")

    def test_new_file_keeps_its_new_time(self):
        self.deploy_then_rebuild({"a.stl": b"solid"})
        # Same content as a deployed file, but nothing is at this key yet.
        self.build("copy.stl", b"solid")
        self.run_script("--previous", str(self.previous))
        self.assertEqual(self.mtime("copy.stl"), BUILD_MTIME)

    def test_unusable_previous_manifest_marks_nothing(self):
        self.build("a.stl", b"solid")
        garbage = self.root / "garbage"
        garbage.write_bytes(b"\xff\xfe\n")
        for args in ((), ("--previous", str(self.root / "absent")),
                     ("--previous", str(garbage))):
            with self.subTest(args=args):
                out = self.run_script(*args)
                self.assertEqual(self.mtime("a.stl"), BUILD_MTIME)
                self.assertIn("0 unchanged, 1 to upload", out)

    def test_paths_with_spaces_round_trip(self):
        name = "sources/my box/lid  v2.scad"
        self.deploy_then_rebuild({name: b"cube(1);"})
        self.run_script("--previous", str(self.previous))
        self.assertEqual(self.mtime(name), UNCHANGED_MTIME)


if __name__ == "__main__":
    unittest.main()
