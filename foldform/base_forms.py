"""Selectable base forms: named, recognizable crease patterns.

`grid.generate_crease_pattern` produces a repeating grid of 4-crease
"plus" vertices. This module adds two more classic single-vertex bases
on top of that same `Vertex`/`Crease` model:

- "waterbomb": the traditional waterbomb-base pattern -- a square sheet
  with both diagonals and both mid-lines creased from the center, 8
  creases meeting at one interior vertex. Folding it is the first step
  toward the waterbomb box.
- "star": a simple n-pointed star -- 2n creases from the center,
  alternating long "point" spokes and short "valley" spokes, evenly
  spaced around the center.

Which base form a seed produces is itself deterministic: `choose_base_form`
hashes the seed into an index over `BASE_FORMS`, and `generate_base_form`
dispatches to the matching generator when no form is requested explicitly.
"""

from __future__ import annotations

import math
import random
from typing import List

from .crease import Crease, Fold, Vertex
from .geometry import Point
from .grid import CreasePattern, generate_crease_pattern, seed_to_int

BASE_FORMS = ("grid", "waterbomb", "star")


def choose_base_form(seed: str) -> str:
    """Deterministically pick one of BASE_FORMS from a seed string."""
    return BASE_FORMS[seed_to_int(seed) % len(BASE_FORMS)]


def _assign_folds(rng: random.Random, crease_count: int) -> List[Fold]:
    """Build a fold list of length `crease_count` with |M - V| == 2.

    Satisfies Maekawa's theorem for a single vertex by construction:
    the majority fold is used for all but `crease_count // 2 - 1`
    creases, and the minority fold (seeded, but otherwise randomly
    placed) for the rest.
    """
    if crease_count < 4 or crease_count % 2 != 0:
        raise ValueError("crease_count must be even and at least 4")

    minority_count = crease_count // 2 - 1
    majority_fold: Fold = rng.choice(["M", "V"])
    minority_fold: Fold = "V" if majority_fold == "M" else "M"
    minority_indices = set(rng.sample(range(crease_count), minority_count))
    return [
        minority_fold if i in minority_indices else majority_fold
        for i in range(crease_count)
    ]


def generate_waterbomb_base(seed: str, size: float = 10.0) -> CreasePattern:
    """Compile a seed into the traditional waterbomb-base crease pattern.

    A square of side `size` is creased from its center to its 4 corners
    (diagonals) and its 4 edge midpoints (mid-lines) -- 8 creases
    meeting at one interior vertex, evenly spaced every 45 degrees, so
    Kawasaki's theorem holds by construction. The seed only decides the
    mountain/valley split (5-3 or 3-1, whichever keeps Maekawa's
    theorem satisfied).
    """
    if size <= 0:
        raise ValueError("size must be positive")

    rng = random.Random(seed_to_int(seed) ^ 0xA5F17)
    center = Point(size / 2.0, size / 2.0)
    half = size / 2.0
    targets = [
        Point(half, 0.0),
        Point(size, 0.0),
        Point(size, half),
        Point(size, size),
        Point(half, size),
        Point(0.0, size),
        Point(0.0, half),
        Point(0.0, 0.0),
    ]
    folds = _assign_folds(rng, len(targets))
    creases = [Crease(start=center, end=target, fold=fold) for target, fold in zip(targets, folds)]
    vertex = Vertex(point=center, creases=creases)

    pattern = CreasePattern(seed=seed, vertices=[vertex], width=size, height=size, form="waterbomb")
    report = pattern.validate()
    if not report.is_valid:
        raise RuntimeError(
            f"generated waterbomb base failed Maekawa/Kawasaki validation:\n{report.summary()}"
        )
    return pattern


def generate_simple_star(seed: str, points: int = 6, size: float = 10.0) -> CreasePattern:
    """Compile a seed into a simple n-pointed star crease pattern.

    `points` long spokes (to the star tips) and `points` short spokes
    (to the indentations) alternate around one interior vertex, spaced
    evenly every 360/(2*points) degrees -- so Kawasaki's theorem holds
    by construction regardless of fold assignment. The seed decides the
    mountain/valley split, kept at |M - V| == 2 to satisfy Maekawa's
    theorem.
    """
    if points < 3:
        raise ValueError("points must be at least 3")
    if size <= 0:
        raise ValueError("size must be positive")

    crease_count = points * 2
    rng = random.Random(seed_to_int(seed) ^ 0x57A5)
    center = Point(size / 2.0, size / 2.0)
    outer_radius = size / 2.0
    inner_radius = size / 4.0

    folds = _assign_folds(rng, crease_count)
    creases = []
    for i, fold in enumerate(folds):
        angle = math.radians(i * 360.0 / crease_count)
        radius = outer_radius if i % 2 == 0 else inner_radius
        end = Point(center.x + radius * math.cos(angle), center.y + radius * math.sin(angle))
        creases.append(Crease(start=center, end=end, fold=fold))
    vertex = Vertex(point=center, creases=creases)

    pattern = CreasePattern(seed=seed, vertices=[vertex], width=size, height=size, form="star")
    report = pattern.validate()
    if not report.is_valid:
        raise RuntimeError(
            f"generated star base failed Maekawa/Kawasaki validation:\n{report.summary()}"
        )
    return pattern


def generate_base_form(seed: str, form: str = None, **kwargs) -> CreasePattern:
    """Compile a seed into a crease pattern using the given (or seed-chosen) base form.

    When `form` is omitted, it is picked deterministically from the seed
    via `choose_base_form`, so a caller that doesn't care which base it
    gets still always gets the same one back for the same seed. Extra
    keyword arguments are forwarded to the matching generator (`rows`/
    `cols`/`cell_size` for "grid", `size` for "waterbomb", `points`/
    `size` for "star").
    """
    if form is None:
        form = choose_base_form(seed)
    if form not in BASE_FORMS:
        raise ValueError(f"unknown base form {form!r}; choose one of {BASE_FORMS}")

    if form == "grid":
        return generate_crease_pattern(seed, **kwargs)
    if form == "waterbomb":
        return generate_waterbomb_base(seed, **kwargs)
    return generate_simple_star(seed, **kwargs)
