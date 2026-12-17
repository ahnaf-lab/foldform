"""Crease and vertex data structures, with Maekawa/Kawasaki validation.

Maekawa's theorem: at any flat-foldable interior vertex, the number of
mountain creases minus the number of valley creases is always +2 or -2.

Kawasaki's theorem: at any flat-foldable interior vertex, the angles
between consecutive creases, taken alternately, sum to 180 degrees each.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Literal

from .geometry import Point, direction_angle

Fold = Literal["M", "V"]


@dataclass(frozen=True)
class Crease:
    start: Point
    end: Point
    fold: Fold

    def other_end(self, point: Point) -> Point:
        if point == self.start:
            return self.end
        if point == self.end:
            return self.start
        raise ValueError("point is not an endpoint of this crease")


@dataclass
class Vertex:
    point: Point
    creases: List[Crease]

    def ordered_creases(self) -> List[Crease]:
        """Creases meeting this vertex, sorted by outgoing angle around it."""
        return sorted(
            self.creases,
            key=lambda c: direction_angle(self.point, c.other_end(self.point)),
        )

    def sector_angles(self) -> List[float]:
        """Consecutive angles (degrees) between neighboring creases, summing to 360."""
        ordered = self.ordered_creases()
        angles = [direction_angle(self.point, c.other_end(self.point)) for c in ordered]
        n = len(angles)
        return [(angles[(i + 1) % n] - angles[i]) % 360 for i in range(n)]

    def maekawa_difference(self) -> int:
        """Count of mountain creases minus valley creases at this vertex."""
        mountains = sum(1 for c in self.creases if c.fold == "M")
        valleys = sum(1 for c in self.creases if c.fold == "V")
        return mountains - valleys

    def satisfies_maekawa(self) -> bool:
        return abs(self.maekawa_difference()) == 2

    def satisfies_kawasaki(self, tolerance: float = 1e-6) -> bool:
        angles = self.sector_angles()
        if len(angles) % 2 != 0 or len(angles) == 0:
            return False
        odd_sum = sum(angles[0::2])
        even_sum = sum(angles[1::2])
        return abs(odd_sum - even_sum) < tolerance

    def is_flat_foldable(self) -> bool:
        return self.satisfies_maekawa() and self.satisfies_kawasaki()
