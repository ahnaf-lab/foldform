"""Geometry primitives shared by crease-pattern vertices and creases."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: float
    y: float


def direction_angle(origin: Point, other: Point) -> float:
    """Angle in degrees of the ray from origin to other, normalized to [0, 360)."""
    angle = math.degrees(math.atan2(other.y - origin.y, other.x - origin.x))
    return angle % 360.0
