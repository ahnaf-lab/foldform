import unittest

from foldform.crease import Crease, Vertex
from foldform.geometry import Point


def plus_vertex(fold_pattern):
    center = Point(0.0, 0.0)
    offsets = [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]
    creases = [
        Crease(start=center, end=Point(dx, dy), fold=fold)
        for (dx, dy), fold in zip(offsets, fold_pattern)
    ]
    return Vertex(point=center, creases=creases)


class MaekawaTests(unittest.TestCase):
    def test_three_one_split_satisfies_maekawa(self):
        vertex = plus_vertex(["M", "M", "M", "V"])
        self.assertTrue(vertex.satisfies_maekawa())
        self.assertEqual(vertex.maekawa_difference(), 2)

    def test_one_three_split_satisfies_maekawa(self):
        vertex = plus_vertex(["V", "V", "V", "M"])
        self.assertTrue(vertex.satisfies_maekawa())
        self.assertEqual(vertex.maekawa_difference(), -2)

    def test_two_two_split_violates_maekawa(self):
        vertex = plus_vertex(["M", "M", "V", "V"])
        self.assertFalse(vertex.satisfies_maekawa())

    def test_all_mountain_violates_maekawa(self):
        vertex = plus_vertex(["M", "M", "M", "M"])
        self.assertFalse(vertex.satisfies_maekawa())


class KawasakiTests(unittest.TestCase):
    def test_right_angle_plus_satisfies_kawasaki(self):
        vertex = plus_vertex(["M", "V", "M", "V"])
        self.assertTrue(vertex.satisfies_kawasaki())

    def test_kawasaki_is_independent_of_fold_assignment(self):
        vertex = plus_vertex(["M", "M", "M", "V"])
        self.assertTrue(vertex.satisfies_kawasaki())

    def test_uneven_angles_violate_kawasaki(self):
        center = Point(0.0, 0.0)
        creases = [
            Crease(start=center, end=Point(1.0, 0.0), fold="M"),
            Crease(start=center, end=Point(0.0, 1.0), fold="V"),
            Crease(start=center, end=Point(-1.0, 0.1), fold="M"),
            Crease(start=center, end=Point(0.0, -1.0), fold="V"),
        ]
        vertex = Vertex(point=center, creases=creases)
        self.assertFalse(vertex.satisfies_kawasaki())


class IsFlatFoldableTests(unittest.TestCase):
    def test_valid_plus_is_flat_foldable(self):
        vertex = plus_vertex(["M", "M", "M", "V"])
        self.assertTrue(vertex.is_flat_foldable())

    def test_invalid_plus_is_not_flat_foldable(self):
        vertex = plus_vertex(["M", "M", "V", "V"])
        self.assertFalse(vertex.is_flat_foldable())


if __name__ == "__main__":
    unittest.main()
