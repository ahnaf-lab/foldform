import unittest
import xml.etree.ElementTree as ET

from foldform import render_svg
from foldform.base_forms import (
    BASE_FORMS,
    choose_base_form,
    generate_base_form,
    generate_simple_star,
    generate_waterbomb_base,
)


class ChooseBaseFormTests(unittest.TestCase):
    def test_result_is_a_known_form(self):
        self.assertIn(choose_base_form("any-seed"), BASE_FORMS)

    def test_same_seed_is_deterministic(self):
        self.assertEqual(choose_base_form("repeatable"), choose_base_form("repeatable"))

    def test_seeds_spread_across_more_than_one_form(self):
        forms = {choose_base_form(f"seed-{i}") for i in range(30)}
        self.assertGreater(len(forms), 1)


class WaterbombBaseTests(unittest.TestCase):
    def test_has_one_vertex_with_eight_creases(self):
        pattern = generate_waterbomb_base("waterbomb-seed")
        self.assertEqual(len(pattern.vertices), 1)
        self.assertEqual(len(pattern.vertices[0].creases), 8)

    def test_is_flat_foldable(self):
        for seed in ["a", "b", "waterbomb-check", "commit-hash-1234"]:
            pattern = generate_waterbomb_base(seed)
            self.assertTrue(pattern.is_valid(), f"seed {seed!r} failed validation")

    def test_same_seed_is_deterministic(self):
        a = generate_waterbomb_base("stable-seed")
        b = generate_waterbomb_base("stable-seed")
        self.assertEqual([c.fold for c in a.creases], [c.fold for c in b.creases])

    def test_corners_reach_the_square_boundary(self):
        pattern = generate_waterbomb_base("corner-check", size=20.0)
        points = {(c.end.x, c.end.y) for c in pattern.creases}
        self.assertIn((0.0, 0.0), points)
        self.assertIn((20.0, 20.0), points)

    def test_rejects_non_positive_size(self):
        with self.assertRaises(ValueError):
            generate_waterbomb_base("x", size=0)


class SimpleStarTests(unittest.TestCase):
    def test_has_one_vertex_with_twice_the_points(self):
        pattern = generate_simple_star("star-seed", points=5)
        self.assertEqual(len(pattern.vertices), 1)
        self.assertEqual(len(pattern.vertices[0].creases), 10)

    def test_is_flat_foldable(self):
        for seed in ["a", "b", "star-check", "commit-hash-5678"]:
            for points in (3, 5, 6, 8):
                pattern = generate_simple_star(seed, points=points)
                self.assertTrue(
                    pattern.is_valid(), f"seed {seed!r} points={points} failed validation"
                )

    def test_same_seed_is_deterministic(self):
        a = generate_simple_star("stable-star-seed")
        b = generate_simple_star("stable-star-seed")
        self.assertEqual([c.fold for c in a.creases], [c.fold for c in b.creases])

    def test_rejects_too_few_points(self):
        with self.assertRaises(ValueError):
            generate_simple_star("x", points=2)


class GenerateBaseFormTests(unittest.TestCase):
    def test_default_form_matches_choose_base_form(self):
        seed = "dispatch-check"
        pattern = generate_base_form(seed)
        self.assertEqual(pattern.form, choose_base_form(seed))

    def test_explicit_form_overrides_seed_choice(self):
        pattern = generate_base_form("some-seed", form="star", points=4)
        self.assertEqual(pattern.form, "star")
        self.assertEqual(len(pattern.vertices[0].creases), 8)

    def test_grid_form_forwards_rows_and_cols(self):
        pattern = generate_base_form("grid-seed", form="grid", rows=2, cols=3)
        self.assertEqual(pattern.form, "grid")
        self.assertEqual(len(pattern.vertices), 6)

    def test_unknown_form_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_base_form("x", form="hexagon")

    def test_waterbomb_and_star_render_as_valid_svg(self):
        for pattern in (generate_base_form("x", form="waterbomb"), generate_base_form("x", form="star")):
            svg = render_svg(pattern)
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
            self.assertEqual(svg.count("<line"), len(pattern.creases))


if __name__ == "__main__":
    unittest.main()
