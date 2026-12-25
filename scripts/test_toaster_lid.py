"""Pins the toaster-lid dimensions, fits, lettering and customizer manifests.

The plate size comes from the operator's tape photos, every fit must stay
generous because the lid cannot be test-fitted, the nameplate must span the
lid less its inset, the lettering must use only glyphs the stroke library
defines and fit the nameplate, and every corner of the manifest ranges must
pass the library's layout asserts.

Run with: python3 -m unittest test_toaster_lid
"""

import itertools
import json
import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECT_DIR = REPO_ROOT / "toaster-lid"
LIBRARY = PROJECT_DIR / "_toaster_lid.scad"
LETTERING = PROJECT_DIR / "_toaster_lid_lettering.scad"
PARTS = (
    "toaster_lid_half_a",
    "toaster_lid_half_b",
    "toaster_lid_nameplate",
    "toaster_lid_assembly",
)
MANIFEST_PARTS = ("toaster_lid_half_a", "toaster_lid_half_b", "toaster_lid_nameplate")
MANIFESTS = tuple(PROJECT_DIR / f"{part}.parameters.json" for part in MANIFEST_PARTS)


def source():
    return LIBRARY.read_text(encoding="utf-8")


def scad_value(name):
    match = re.search(rf"^{name}\s*=\s*([^;]+);", source(), re.M)
    if match is None:
        raise AssertionError(f"{name} not found in {LIBRARY.name}")
    return match.group(1).strip()


def scad_number(name):
    return float(scad_value(name))


def scad_string(name):
    value = scad_value(name)
    if not (value.startswith('"') and value.endswith('"')):
        raise AssertionError(f"{name} is not a string literal")
    return value[1:-1]


def to_python(expr):
    expr = expr.replace("&&", " and ")
    expr = re.sub(r"\btrue\b", "True", expr)
    return re.sub(r"\bfalse\b", "False", expr)


def library_program():
    """Top-level assignments and assert conditions, compiled as Python."""
    text = re.sub(r"//[^\n]*", "", source())
    assignments = [
        (name, compile(to_python(expr), name, "eval"))
        for name, expr in re.findall(r"^([A-Za-z_]\w*)\s*=\s*([^;]+);", text, re.M)
    ]
    asserts = [
        (message, compile(f"({to_python(cond)})", message, "eval"))
        for cond, message in re.findall(
            r'^assert\((.*?),\s*"([^"]*)"\);', text, re.M | re.S
        )
    ]
    return assignments, asserts


def evaluate(program, overrides):
    """Evaluates like openscad -D: an override replaces its assignment."""
    assignments, asserts = program
    env = {"min": min, "max": max, "abs": abs}
    for name, code in assignments:
        env[name] = overrides[name] if name in overrides else eval(code, env)
    return env, [message for message, code in asserts if not eval(code, env)]


def glyph_widths():
    """Character -> grid width, parsed from the lettering library's table."""
    text = LETTERING.read_text(encoding="utf-8")
    return {
        char: float(width)
        for char, width in re.findall(r'\["(.)",\s*([0-9.]+),', text)
    }


def line_width(s, u, t, track):
    """Python port of stroke_line_w in _toaster_lid_lettering.scad."""
    widths = glyph_widths()
    return sum(widths[c] * u + t + track * u for c in s) - track * u


class ToasterLidTests(unittest.TestCase):
    def test_every_part_has_a_renderable(self):
        for part in PARTS:
            with self.subTest(part=part):
                scad = (PROJECT_DIR / f"{part}.scad").read_text(encoding="utf-8")
                self.assertIn("include <_toaster_lid.scad>", scad)

    def test_manifests_exist_for_printable_parts_only(self):
        found = sorted(p.name for p in PROJECT_DIR.glob("*.parameters.json"))
        self.assertEqual(found, sorted(p.name for p in MANIFESTS))

    def test_measured_plate(self):
        self.assertEqual(scad_number("plate_l"), 352)
        self.assertEqual(scad_number("plate_w"), 119)

    def test_fits_stay_generous(self):
        self.assertGreaterEqual(scad_number("clearance"), 2.5)
        self.assertGreaterEqual(scad_number("lever_slot_w"), 44)
        self.assertGreaterEqual(scad_number("tab_slot_w"), 44)
        self.assertGreaterEqual(scad_number("joint_fit"), 0.8)
        self.assertGreaterEqual(scad_number("seam_gap"), 0.8)

    def test_nameplate_spans_the_lid_less_its_inset(self):
        env, failures = evaluate(library_program(), {})
        self.assertEqual(failures, [])
        self.assertGreaterEqual(env["plate_tag_inset"], 2)
        self.assertAlmostEqual(
            env["plate_tag_w"], env["outer_w"] - 2 * env["plate_tag_inset"]
        )

    def test_labels_are_exact_and_have_glyphs(self):
        self.assertEqual(scad_string("label_1"), "GLUTEN-FREE ONLY.")
        self.assertEqual(scad_string("label_2"), "VIOLATORS WILL BE TOASTED.")
        widths = glyph_widths()
        for name in ("label_1", "label_2"):
            for char in scad_string(name):
                with self.subTest(label=name, char=char):
                    self.assertIn(char, widths)

    def test_lettering_fits_the_nameplate_length(self):
        env, _ = evaluate(library_program(), {})
        limit = env["plate_tag_l"] - 2 * env["label_margin"]
        track = env["label_track"]
        for n in ("1", "2"):
            with self.subTest(line=n):
                w = line_width(
                    env[f"label_{n}"], env[f"label_{n}_u"], env[f"label_{n}_t"], track
                )
                self.assertLessEqual(w, limit)

    def test_manifests_match_the_library(self):
        for path in MANIFESTS:
            for entry in json.loads(path.read_text(encoding="utf-8"))["parameters"]:
                with self.subTest(manifest=path.name, name=entry["name"]):
                    value = scad_value(entry["name"])
                    if entry["type"] == "boolean":
                        self.assertEqual(value, str(entry["default"]).lower())
                    else:
                        self.assertAlmostEqual(float(value), entry["default"])
                        self.assertLessEqual(entry["min"], entry["default"])
                        self.assertLessEqual(entry["default"], entry["max"])

    def test_manifest_range_corners_pass_the_asserts(self):
        program = library_program()
        for path in MANIFESTS:
            ends = []
            for entry in json.loads(path.read_text(encoding="utf-8"))["parameters"]:
                if entry["type"] == "boolean":
                    values = (False, True)
                else:
                    values = (entry["min"], entry["max"])
                ends.append([(entry["name"], v) for v in values])
            for combo in itertools.product(*ends):
                failures = evaluate(program, dict(combo))[1]
                self.assertEqual(failures, [], f"{path.name}: {dict(combo)}")


if __name__ == "__main__":
    unittest.main()
