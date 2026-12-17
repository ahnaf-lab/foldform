import unittest

from foldform import generate_crease_pattern, seed_to_int


class SeedToIntTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(seed_to_int("abc123"), seed_to_int("abc123"))

    def test_different_seeds_differ(self):
        self.assertNotEqual(seed_to_int("abc123"), seed_to_int("abc124"))


class GeneratePatternTests(unittest.TestCase):
    def test_same_seed_is_deterministic(self):
        a = generate_crease_pattern("hello world", rows=3, cols=3)
        b = generate_crease_pattern("hello world", rows=3, cols=3)
        self.assertEqual([c.fold for c in a.creases], [c.fold for c in b.creases])

    def test_different_seeds_usually_differ(self):
        a = generate_crease_pattern("commit-aaa111", rows=4, cols=4)
        b = generate_crease_pattern("commit-bbb222", rows=4, cols=4)
        self.assertNotEqual([c.fold for c in a.creases], [c.fold for c in b.creases])

    def test_grid_topology_is_fixed(self):
        pattern = generate_crease_pattern("topology-check", rows=5, cols=4)
        self.assertEqual(len(pattern.vertices), 20)
        for vertex in pattern.vertices:
            self.assertEqual(len(vertex.creases), 4)

    def test_generated_pattern_passes_validation(self):
        pattern = generate_crease_pattern("validated-seed", rows=6, cols=6)
        self.assertTrue(pattern.is_valid())
        self.assertEqual(pattern.violations(), [])

    def test_rejects_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            generate_crease_pattern("x", rows=0, cols=3)

    def test_rejects_non_positive_cell_size(self):
        with self.assertRaises(ValueError):
            generate_crease_pattern("x", cell_size=0)

    def test_vertex_positions_match_grid_spacing(self):
        pattern = generate_crease_pattern("spacing-check", rows=2, cols=2, cell_size=10.0)
        points = {(v.point.x, v.point.y) for v in pattern.vertices}
        self.assertEqual(points, {(5.0, 5.0), (15.0, 5.0), (5.0, 15.0), (15.0, 15.0)})


if __name__ == "__main__":
    unittest.main()
