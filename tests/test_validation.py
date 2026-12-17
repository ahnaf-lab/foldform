import unittest

from foldform import generate_crease_pattern
from foldform.crease import Crease, Vertex
from foldform.geometry import Point
from foldform.validation import validate_pattern, validate_vertex


def plus_vertex(fold_pattern, offsets=None):
    center = Point(0.0, 0.0)
    offsets = offsets or [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]
    creases = [
        Crease(start=center, end=Point(dx, dy), fold=fold)
        for (dx, dy), fold in zip(offsets, fold_pattern)
    ]
    return Vertex(point=center, creases=creases)


class ValidateVertexTests(unittest.TestCase):
    def test_valid_vertex_has_no_reasons(self):
        vertex = plus_vertex(["M", "M", "M", "V"])
        report = validate_vertex(vertex)
        self.assertTrue(report.is_valid)
        self.assertEqual(report.reasons, ())
        self.assertEqual(report.maekawa_difference, 2)

    def test_maekawa_violation_is_reported(self):
        vertex = plus_vertex(["M", "M", "V", "V"])
        report = validate_vertex(vertex)
        self.assertFalse(report.maekawa_ok)
        self.assertEqual(report.maekawa_difference, 0)
        self.assertTrue(any("Maekawa" in reason for reason in report.reasons))

    def test_kawasaki_violation_is_reported_with_nonzero_imbalance(self):
        center = Point(0.0, 0.0)
        creases = [
            Crease(start=center, end=Point(1.0, 0.0), fold="M"),
            Crease(start=center, end=Point(0.0, 1.0), fold="V"),
            Crease(start=center, end=Point(-1.0, 0.1), fold="M"),
            Crease(start=center, end=Point(0.0, -1.0), fold="V"),
        ]
        vertex = Vertex(point=center, creases=creases)
        report = validate_vertex(vertex)
        self.assertFalse(report.kawasaki_ok)
        self.assertGreater(report.kawasaki_imbalance, 0.0)
        self.assertTrue(any("Kawasaki" in reason for reason in report.reasons))

    def test_odd_crease_count_fails_kawasaki_with_reason(self):
        center = Point(0.0, 0.0)
        creases = [
            Crease(start=center, end=Point(1.0, 0.0), fold="M"),
            Crease(start=center, end=Point(0.0, 1.0), fold="V"),
            Crease(start=center, end=Point(-1.0, 0.0), fold="M"),
        ]
        vertex = Vertex(point=center, creases=creases)
        report = validate_vertex(vertex)
        self.assertFalse(report.kawasaki_ok)
        self.assertEqual(report.kawasaki_imbalance, float("inf"))
        self.assertTrue(any("even number" in reason for reason in report.reasons))


class ValidatePatternTests(unittest.TestCase):
    def test_aggregates_violations_across_vertices(self):
        good = plus_vertex(["M", "M", "M", "V"])
        bad = plus_vertex(["M", "M", "V", "V"])
        result = validate_pattern([good, bad])
        self.assertFalse(result.is_valid)
        self.assertEqual(len(result.violations), 1)
        self.assertIs(result.violations[0].vertex, bad)

    def test_all_good_vertices_produce_valid_report(self):
        good_a = plus_vertex(["M", "M", "M", "V"])
        good_b = plus_vertex(["V", "V", "V", "M"])
        result = validate_pattern([good_a, good_b])
        self.assertTrue(result.is_valid)
        self.assertEqual(result.violations, [])

    def test_summary_mentions_violating_vertex(self):
        bad = plus_vertex(["M", "M", "V", "V"])
        result = validate_pattern([bad])
        summary = result.summary()
        self.assertIn("1 of 1", summary)
        self.assertIn("Maekawa", summary)


class CreasePatternValidateTests(unittest.TestCase):
    def test_generated_pattern_validate_matches_is_valid(self):
        pattern = generate_crease_pattern("validate-method-check", rows=4, cols=4)
        report = pattern.validate()
        self.assertTrue(report.is_valid)
        self.assertEqual(report.violations, [])
        self.assertEqual(len(report.vertex_reports), len(pattern.vertices))


if __name__ == "__main__":
    unittest.main()
