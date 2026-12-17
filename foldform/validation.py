"""Detailed fold-validation reporting for crease-pattern vertices.

`Vertex.satisfies_maekawa()` and `Vertex.satisfies_kawasaki()` in
crease.py answer yes/no. This module turns those checks into a report
that explains *why* a vertex fails -- how far off the mountain/valley
count or the Kawasaki angle sums are -- so a generator or caller can
diagnose a bad crease pattern instead of only learning that it is bad.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

from .crease import Vertex

_DEFAULT_TOLERANCE = 1e-6


@dataclass(frozen=True)
class VertexReport:
    """Maekawa/Kawasaki diagnostics for a single vertex."""

    vertex: Vertex
    maekawa_difference: int
    kawasaki_imbalance: float
    reasons: Tuple[str, ...]

    @property
    def maekawa_ok(self) -> bool:
        return abs(self.maekawa_difference) == 2

    @property
    def kawasaki_ok(self) -> bool:
        return self.kawasaki_imbalance < _DEFAULT_TOLERANCE

    @property
    def is_valid(self) -> bool:
        return self.maekawa_ok and self.kawasaki_ok


def validate_vertex(vertex: Vertex, tolerance: float = _DEFAULT_TOLERANCE) -> VertexReport:
    """Check a single vertex against Maekawa's and Kawasaki's theorems."""
    maekawa_difference = vertex.maekawa_difference()
    maekawa_ok = abs(maekawa_difference) == 2

    angles = vertex.sector_angles()
    if len(angles) == 0 or len(angles) % 2 != 0:
        kawasaki_imbalance = float("inf")
        kawasaki_ok = False
    else:
        odd_sum = sum(angles[0::2])
        even_sum = sum(angles[1::2])
        kawasaki_imbalance = abs(odd_sum - even_sum)
        kawasaki_ok = kawasaki_imbalance < tolerance

    reasons: List[str] = []
    if not maekawa_ok:
        reasons.append(
            f"Maekawa violation: mountain-minus-valley count is "
            f"{maekawa_difference:+d}, expected +2 or -2"
        )
    if not kawasaki_ok:
        if kawasaki_imbalance == float("inf"):
            reasons.append(
                f"Kawasaki violation: vertex has {len(angles)} creases, "
                "an even number is required to form alternating angle sums"
            )
        else:
            reasons.append(
                f"Kawasaki violation: alternating angle sums differ by "
                f"{kawasaki_imbalance:.6f} degrees, expected 0"
            )

    return VertexReport(
        vertex=vertex,
        maekawa_difference=maekawa_difference,
        kawasaki_imbalance=kawasaki_imbalance,
        reasons=tuple(reasons),
    )


@dataclass(frozen=True)
class ValidationReport:
    """Aggregated Maekawa/Kawasaki diagnostics for a whole crease pattern."""

    vertex_reports: Tuple[VertexReport, ...]

    @property
    def is_valid(self) -> bool:
        return all(report.is_valid for report in self.vertex_reports)

    @property
    def violations(self) -> List[VertexReport]:
        return [report for report in self.vertex_reports if not report.is_valid]

    def summary(self) -> str:
        if self.is_valid:
            return f"all {len(self.vertex_reports)} vertices are flat-foldable"
        lines = [
            f"{len(self.violations)} of {len(self.vertex_reports)} "
            "vertices violate flat-foldability:"
        ]
        for report in self.violations:
            point = report.vertex.point
            for reason in report.reasons:
                lines.append(f"  vertex ({point.x:g}, {point.y:g}): {reason}")
        return "\n".join(lines)


def validate_pattern(
    vertices: Iterable[Vertex], tolerance: float = _DEFAULT_TOLERANCE
) -> ValidationReport:
    """Validate every vertex in `vertices` and aggregate the results."""
    return ValidationReport(
        vertex_reports=tuple(
            validate_vertex(vertex, tolerance=tolerance) for vertex in vertices
        )
    )
