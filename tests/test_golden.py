"""Golden-file tests: fixed seeds must keep producing byte-identical output.

Unlike the determinism tests elsewhere (which only compare two fresh runs
against each other), these tests compare a fresh run against a fixture
committed under tests/golden/ -- so an unintended change to the crease
math, the fold assignment, or the SVG renderer is caught even if it is
still internally self-consistent.
"""

import json
import os
import unittest

from foldform import generate_crease_pattern, render_svg
from foldform.base_forms import generate_simple_star, generate_waterbomb_base

_GOLDEN_DIR = os.path.join(os.path.dirname(__file__), "golden")

_CASES = {
    "grid": lambda: generate_crease_pattern(
        "golden-grid-seed-001", rows=3, cols=4, cell_size=10.0, arm_length=3.5
    ),
    "waterbomb": lambda: generate_waterbomb_base("golden-waterbomb-seed-001", size=12.0),
    "star": lambda: generate_simple_star("golden-star-seed-001", points=5, size=14.0),
}


def _load_json(name):
    path = os.path.join(_GOLDEN_DIR, f"{name}.json")
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _load_svg(name):
    path = os.path.join(_GOLDEN_DIR, f"{name}.svg")
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def _pattern_to_dict(pattern):
    return {
        "seed": pattern.seed,
        "form": pattern.form,
        "width": pattern.width,
        "height": pattern.height,
        "vertices": [{"point": [v.point.x, v.point.y]} for v in pattern.vertices],
        "creases": [
            {"start": [c.start.x, c.start.y], "end": [c.end.x, c.end.y], "fold": c.fold}
            for c in pattern.creases
        ],
    }


class GoldenCoordinatesTests(unittest.TestCase):
    """Each fixed seed must keep producing the exact crease coordinates on file."""

    def test_grid_matches_golden_coordinates(self):
        pattern = _CASES["grid"]()
        self.assertEqual(_pattern_to_dict(pattern), _load_json("grid"))

    def test_waterbomb_matches_golden_coordinates(self):
        pattern = _CASES["waterbomb"]()
        self.assertEqual(_pattern_to_dict(pattern), _load_json("waterbomb"))

    def test_star_matches_golden_coordinates(self):
        pattern = _CASES["star"]()
        self.assertEqual(_pattern_to_dict(pattern), _load_json("star"))


class GoldenSvgTests(unittest.TestCase):
    """Each fixed seed must keep producing byte-identical SVG output."""

    def test_grid_matches_golden_svg(self):
        pattern = _CASES["grid"]()
        self.assertEqual(render_svg(pattern), _load_svg("grid"))

    def test_waterbomb_matches_golden_svg(self):
        pattern = _CASES["waterbomb"]()
        self.assertEqual(render_svg(pattern), _load_svg("waterbomb"))

    def test_star_matches_golden_svg(self):
        pattern = _CASES["star"]()
        self.assertEqual(render_svg(pattern), _load_svg("star"))


class GoldenPatternsStillValidateTests(unittest.TestCase):
    """The pinned golden patterns must still satisfy Maekawa/Kawasaki."""

    def test_all_golden_patterns_are_flat_foldable(self):
        for name, build in _CASES.items():
            pattern = build()
            self.assertTrue(pattern.is_valid(), f"golden pattern {name!r} failed validation")


if __name__ == "__main__":
    unittest.main()
