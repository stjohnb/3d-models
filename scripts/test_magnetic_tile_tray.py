"""Pins the magnetic-tile-tray measurements, footprint and customizer manifests.

The tile and insert sizes come from the operator's caliper photos, the tray
must fit the usable bed in one piece, the unit counts must give 19 windows, the
side walls' step and its rounded corner must stay clear of the windows, and
every corner of the manifest ranges must pass the library's layout asserts.

Run with: python3 -m unittest test_magnetic_tile_tray
"""

import itertools
import json
import math
import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECT_DIR = REPO_ROOT / "magnetic-tile-tray"
LIBRARY = PROJECT_DIR / "_magnetic_tile_tray.scad"
PARTS = ("magnetic_tile_tray", "magnetic_tile_window_test", "magnetic_tile_well_test")
MANIFESTS = tuple(PROJECT_DIR / f"{part}.parameters.json" for part in PARTS)


def source():
    return LIBRARY.read_text(encoding="utf-8")


def scad_number(name):
    match = re.search(rf"^{name}\s*=\s*([^;]+);", source(), re.M)
    if match is None:
        raise AssertionError(f"{name} not found in {LIBRARY.name}")
    return float(match.group(1))


def manifest_parameters(path):
    return json.loads(path.read_text(encoding="utf-8"))["parameters"]


def library_program():
    """Top-level assignments and assert conditions, compiled as Python."""
    text = re.sub(r"//[^\n]*", "", source())
    assignments = [
        (name, compile(expr, name, "eval"))
        for name, expr in re.findall(r"^([A-Za-z_]\w*)\s*=\s*([^;]+);", text, re.M)
    ]
    asserts = [
        (message, compile(f"({cond.replace('&&', ' and ')})", message, "eval"))
        for cond, message in re.findall(
            r'^assert\((.*?),\s*"([^"]*)"\);', text, re.M | re.S
        )
    ]
    return assignments, asserts


def evaluate(program, overrides):
    """Evaluates like openscad -D: an override replaces its assignment."""
    assignments, asserts = program
    env = {"sqrt": math.sqrt}
    for name, code in assignments:
        env[name] = overrides[name] if name in overrides else eval(code, env)
    return env, [message for message, code in asserts if not eval(code, env)]


class MagneticTileTrayTests(unittest.TestCase):
    def test_every_part_has_a_renderable(self):
        for part in PARTS:
            with self.subTest(part=part):
                scad = (PROJECT_DIR / f"{part}.scad").read_text(encoding="utf-8")
                self.assertIn("include <_magnetic_tile_tray.scad>", scad)
                self.assertIn(f"\n{part}();", scad)

    def test_caliper_measurements(self):
        self.assertEqual(scad_number("tile_sq"), 74.87)
        self.assertEqual(scad_number("tile_rect_w"), 37.33)
        self.assertEqual(scad_number("insert_w"), 49.82)

    def test_every_assert_is_parsed(self):
        _, asserts = library_program()
        self.assertGreater(len(asserts), 0)
        self.assertEqual(len(asserts), len(re.findall(r"^assert\(", source(), re.M)))

    def test_tray_fits_the_bed(self):
        env, failures = evaluate(library_program(), {})
        self.assertEqual(failures, [])
        self.assertEqual(env["bed_limit"], 250)
        self.assertLessEqual(env["out_x"], env["bed_limit"])
        self.assertLessEqual(env["out_y"], env["bed_limit"])

    def test_unit_counts_give_19_windows(self):
        env, _ = evaluate(library_program(), {})
        front = env["grid_cols"] * env["front_units"]
        back = env["grid_cols"] * env["back_units"]
        sides = 2 * (
            env["front_units"] + (env["grid_rows"] - 1) * env["back_units"]
        )
        self.assertEqual((back, sides, front), (6, 10, 3))

    def test_step_is_clear_of_the_side_windows(self):
        env, _ = evaluate(library_program(), {})
        front_window_end = env["cell"] / 2 + env["window_w"] / 2
        next_window_start = env["pitch"] + env["cell"] / 2 - env["window_w"] / 2
        self.assertGreaterEqual(env["step_y"] - front_window_end, 14)
        self.assertGreaterEqual(next_window_start - env["step_y"], 14)

    def test_rounded_step_corner_leaves_wall_beside_the_window(self):
        env, failures = evaluate(library_program(), {})
        self.assertEqual(failures, [])
        self.assertGreaterEqual(env["corner_wall"], 8)
        self.assertAlmostEqual(env["corner_wall"], 10.6, places=1)

    def test_oversized_step_radius_trips_the_assert(self):
        _, failures = evaluate(library_program(), {"step_r": 40})
        self.assertEqual(
            failures,
            ["too little wall between the rounded step corner and the window"],
        )

    def test_back_row_walls_follow_the_back_wall(self):
        for units in (1, 2):
            with self.subTest(back_units=units):
                env, failures = evaluate(library_program(), {"back_units": units})
                self.assertEqual(failures, [])
                self.assertAlmostEqual(env["back_divider_h"], units * env["unit_h"])

    def test_well_test_slice_stays_below_the_window_sills(self):
        env, _ = evaluate(library_program(), {})
        sill = env["floor_t"] + env["unit_h"] / 2 - env["window_w"] / 2
        self.assertLess(env["floor_t"] + env["well_test_h"], sill)

    def test_well_test_manifest_copies_the_tray_entries(self):
        tray, well = (
            {
                entry["name"]: entry
                for entry in manifest_parameters(PROJECT_DIR / f"{part}.parameters.json")
            }
            for part in ("magnetic_tile_tray", "magnetic_tile_well_test")
        )
        self.assertEqual(
            set(well), {"well_clear", "wall_t", "tile_tall_h", "tile_tall_apex"}
        )
        for name, entry in well.items():
            with self.subTest(name=name):
                self.assertEqual(entry, tray[name])

    def test_manifests_match_the_library(self):
        for path in MANIFESTS:
            for entry in manifest_parameters(path):
                with self.subTest(manifest=path.name, name=entry["name"]):
                    self.assertAlmostEqual(scad_number(entry["name"]), entry["default"])
                    self.assertLessEqual(entry["min"], entry["default"])
                    self.assertLessEqual(entry["default"], entry["max"])

    def test_manifest_range_corners_pass_the_asserts(self):
        program = library_program()
        for path in MANIFESTS:
            ends = [
                [(entry["name"], entry[end]) for end in ("min", "max")]
                for entry in manifest_parameters(path)
            ]
            for combo in itertools.product(*ends):
                failures = evaluate(program, dict(combo))[1]
                self.assertEqual(failures, [], f"{path.name}: {dict(combo)}")


if __name__ == "__main__":
    unittest.main()
