"""Pins the can-dispenser height and depth budget, parts and customizer manifests.

Four levels of six 75 mm tins fit a 337 x 490 mm shelf opening with 2 mm spare
in height, so the budget figures are fixed here, and every corner of the
manifest ranges must pass the library's layout asserts and keep the seam bolts
and under straps clear of their neighbours.

Run with: python3 -m unittest test_can_dispenser
"""

import itertools
import json
import math
import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECT_DIR = REPO_ROOT / "can-dispenser"
LIBRARY = PROJECT_DIR / "_can_dispenser.scad"
PANELS = {
    f"can_dispenser_wall_{side}_{depth}_{height}": f"print_panel({s}, {b}, {u});"
    for (side, s), (depth, b), (height, u) in itertools.product(
        (("left", -1), ("right", 1)),
        (("front", 0), ("back", 1)),
        (("lower", 0), ("upper", 1)),
    )
}
PARTS = {
    **PANELS,
    **{
        name: f"{name}();"
        for name in (
            "can_dispenser_assembly",
            "can_dispenser_key",
            "can_dispenser_strap",
            "can_dispenser_back_tie",
        )
    },
}
PANEL_PARAMETERS = ["tin_d", "levels", "shelf_h", "ramp_deg", "stop_h"]
TOO_BIG = "too little room between a tin and the ledge above: tin too big for this many levels"


def source():
    return LIBRARY.read_text(encoding="utf-8")


def manifest(part):
    path = PROJECT_DIR / f"{part}.parameters.json"
    entries = json.loads(path.read_text(encoding="utf-8"))["parameters"]
    return {entry["name"]: entry for entry in entries}


def library_program():
    """Top-level assignments and assert conditions, compiled as Python.

    List comprehensions (bolt_zs) are OpenSCAD-only syntax and are skipped;
    bolt_heights() below repeats that one.
    """
    text = re.sub(r"//[^\n]*", "", source())
    assignments = [
        (name, compile(expr, name, "eval"))
        for name, expr in re.findall(r"^([A-Za-z_]\w*)\s*=\s*([^;]+);", text, re.M)
        if not re.match(r"\[\s*for\b", expr)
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
    env = {
        "sqrt": math.sqrt,
        "sin": lambda deg: math.sin(math.radians(deg)),
        "cos": lambda deg: math.cos(math.radians(deg)),
        "tan": lambda deg: math.tan(math.radians(deg)),
    }
    for name, code in assignments:
        env[name] = overrides[name] if name in overrides else eval(code, env)
    return env, [message for message, code in asserts if not eval(code, env)]


def line_z(env, level, y):
    return (
        env["base_h"]
        + level * env["level_pitch"]
        + (y - env["y_c0"]) * env["tan"](env["ramp_deg"])
    )


def bolt_heights(env):
    return [
        line_z(env, k, env["split_y"])
        + (env["tin_r"] + 14 if k == 0 else env["tin_r"] / 2)
        for k in range(env["levels"])
    ]


def range_corners(part):
    ends = [
        [(name, entry[end]) for end in ("min", "max")]
        for name, entry in manifest(part).items()
    ]
    return [dict(combo) for combo in itertools.product(*ends)]


class CanDispenserTests(unittest.TestCase):
    def test_every_part_has_a_renderable(self):
        renderables = {path.stem for path in PROJECT_DIR.glob("can_*.scad")}
        self.assertEqual(renderables, set(PARTS))
        for part, call in PARTS.items():
            with self.subTest(part=part):
                scad = (PROJECT_DIR / f"{part}.scad").read_text(encoding="utf-8")
                self.assertIn("include <_can_dispenser.scad>", scad)
                self.assertTrue(scad.endswith(f"\n{call}\n"))

    def test_every_assert_is_parsed(self):
        _, asserts = library_program()
        self.assertEqual(len(asserts), 12)
        self.assertEqual(len(asserts), len(re.findall(r"^assert\(", source(), re.M)))

    def test_bolt_heights_match_the_library(self):
        self.assertIn(
            "bolt_zs = [for (k = [0 : levels - 1]) "
            "line_z(k, split_y) + (k == 0 ? tin_r + 14 : tin_r / 2)];",
            source(),
        )

    def test_shelf_budget(self):
        env, failures = evaluate(library_program(), {})
        self.assertEqual(failures, [])
        self.assertEqual((env["shelf_h"], env["shelf_d"]), (337, 490))
        self.assertEqual((env["levels"], env["tins_deep"]), (4, 6))
        self.assertAlmostEqual(env["level_pitch"], 81.0, places=1)
        self.assertAlmostEqual(env["top_tin_z"], 335.0, places=1)
        self.assertAlmostEqual(env["wall_back"], 468.0, places=1)
        self.assertAlmostEqual(env["ledge_gap"], 3.55, places=2)
        self.assertAlmostEqual(env["split_z"], 149.6, places=1)

    def test_largest_tin_at_four_levels(self):
        program = library_program()
        self.assertEqual(evaluate(program, {"tin_d": 75.3})[1], [])
        self.assertIn(TOO_BIG, evaluate(program, {"tin_d": 75.5})[1])
        self.assertEqual(evaluate(program, {"tin_d": 75.5, "levels": 3})[1], [])

    def test_manifest_parameters(self):
        expected = {part: PANEL_PARAMETERS for part in PANELS}
        expected["can_dispenser_assembly"] = ["tin_d", "tin_l", *PANEL_PARAMETERS[1:]]
        expected["can_dispenser_strap"] = ["tin_l"]
        expected["can_dispenser_back_tie"] = ["tin_l"]
        found = {
            path.name.removesuffix(".parameters.json")
            for path in PROJECT_DIR.glob("*.parameters.json")
        }
        self.assertEqual(found, set(expected))
        for part, names in expected.items():
            with self.subTest(part=part):
                self.assertEqual(list(manifest(part)), names)

    def test_shared_manifest_entries_are_identical(self):
        assembly = manifest("can_dispenser_assembly")
        for part in (*PANELS, "can_dispenser_strap", "can_dispenser_back_tie"):
            for name, entry in manifest(part).items():
                with self.subTest(part=part, name=name):
                    self.assertEqual(entry, assembly[name])

    def test_manifest_defaults_match_the_library(self):
        env, _ = evaluate(library_program(), {})
        for name, entry in manifest("can_dispenser_assembly").items():
            with self.subTest(name=name):
                self.assertEqual(env[name], entry["default"])
                self.assertLessEqual(entry["min"], entry["default"])
                self.assertLessEqual(entry["default"], entry["max"])

    # The assembly's manifest holds every other part's entries, so its range
    # corners cover them all.
    def test_manifest_range_corners_pass_the_asserts(self):
        program = library_program()
        for combo in range_corners("can_dispenser_assembly"):
            self.assertEqual(evaluate(program, combo)[1], [], combo)

    def test_bolts_stay_clear_of_the_horizontal_seam(self):
        program = library_program()
        for combo in range_corners("can_dispenser_assembly"):
            env, _ = evaluate(program, combo)
            for z in bolt_heights(env):
                self.assertGreaterEqual(abs(z - env["split_z"]), 14, combo)

    def test_under_straps_pass_below_the_bottom_ledge(self):
        program = library_program()
        for combo in range_corners("can_dispenser_assembly"):
            env, _ = evaluate(program, combo)
            front, rear = env["under_ys"]
            bump = line_z(env, 0, front) + env["stop_h"] - env["ledge_t"]
            ledge = line_z(env, 0, rear) - env["ledge_t"]
            self.assertGreater(bump, env["strap_t"], combo)
            self.assertGreater(ledge, env["strap_t"], combo)


if __name__ == "__main__":
    unittest.main()
