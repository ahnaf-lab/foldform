"""Deterministic crease-pattern grid generator.

The base fold topology is fixed: every interior vertex is a 4-crease
"plus" with arms pointing N/E/S/W, spaced on a regular grid. Only the
mountain/valley labeling varies per vertex, derived from a hash of the
seed string -- so the vertex positions and angles (and therefore
Kawasaki's theorem) hold by construction, while each vertex's fold
assignment is built to satisfy Maekawa's theorem (a 3-1 mountain/valley
split) before being double-checked.
"""

from __future__ import annotations

import hashlib
import random
from typing import List

from .crease import Crease, Fold, Vertex
from .geometry import Point
from .validation import ValidationReport, validate_pattern

_ARM_OFFSETS = [(0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)]  # N, E, S, W


def seed_to_int(seed: str) -> int:
    """Hash an arbitrary seed string into a deterministic, large integer."""
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return int(digest, 16)


class CreasePattern:
    def __init__(
        self,
        seed: str,
        vertices: List[Vertex],
        rows: int = None,
        cols: int = None,
        cell_size: float = None,
        width: float = None,
        height: float = None,
        form: str = "grid",
    ):
        if width is None or height is None:
            if rows is None or cols is None or cell_size is None:
                raise ValueError(
                    "either width/height or rows/cols/cell_size must be given"
                )
            width = cols * cell_size
            height = rows * cell_size

        self.seed = seed
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.vertices = vertices
        self.width = width
        self.height = height
        self.form = form

    @property
    def creases(self) -> List[Crease]:
        result: List[Crease] = []
        for vertex in self.vertices:
            result.extend(vertex.creases)
        return result

    def validate(self) -> ValidationReport:
        """Check every vertex against Maekawa's and Kawasaki's theorems."""
        return validate_pattern(self.vertices)

    def is_valid(self) -> bool:
        return self.validate().is_valid

    def violations(self) -> List[Vertex]:
        return [report.vertex for report in self.validate().violations]


def generate_crease_pattern(
    seed: str,
    rows: int = 5,
    cols: int = 5,
    cell_size: float = 10.0,
    arm_length: float = 3.5,
) -> CreasePattern:
    """Compile a seed string into a validated crease-pattern grid.

    The same seed always produces the same pattern: `random.Random` is
    seeded from a sha256 hash of the seed string, so the fold labeling
    is reproducible across runs and machines.
    """
    if rows < 1 or cols < 1:
        raise ValueError("rows and cols must be positive")
    if cell_size <= 0 or arm_length <= 0:
        raise ValueError("cell_size and arm_length must be positive")

    rng = random.Random(seed_to_int(seed))
    vertices: List[Vertex] = []

    for row in range(rows):
        for col in range(cols):
            center = Point(col * cell_size + cell_size / 2, row * cell_size + cell_size / 2)
            minority_index = rng.randrange(4)
            majority_fold: Fold = rng.choice(["M", "V"])
            minority_fold: Fold = "V" if majority_fold == "M" else "M"

            creases = []
            for i, (dx, dy) in enumerate(_ARM_OFFSETS):
                end = Point(center.x + dx * arm_length, center.y + dy * arm_length)
                fold = minority_fold if i == minority_index else majority_fold
                creases.append(Crease(start=center, end=end, fold=fold))

            vertices.append(Vertex(point=center, creases=creases))

    pattern = CreasePattern(
        seed=seed, rows=rows, cols=cols, cell_size=cell_size, vertices=vertices, form="grid"
    )
    report = pattern.validate()
    if not report.is_valid:
        raise RuntimeError(
            f"generated crease pattern failed Maekawa/Kawasaki validation:\n"
            f"{report.summary()}"
        )
    return pattern
