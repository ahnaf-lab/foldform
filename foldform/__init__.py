"""foldform: deterministically compile seed strings into flat-foldable crease patterns."""

from .base_forms import (
    BASE_FORMS,
    choose_base_form,
    generate_base_form,
    generate_simple_star,
    generate_waterbomb_base,
)
from .crease import Crease, Vertex
from .geometry import Point
from .grid import CreasePattern, generate_crease_pattern, seed_to_int
from .render import render_svg, save_svg
from .validation import ValidationReport, VertexReport, validate_pattern

__all__ = [
    "Crease",
    "Vertex",
    "Point",
    "CreasePattern",
    "generate_crease_pattern",
    "seed_to_int",
    "BASE_FORMS",
    "choose_base_form",
    "generate_base_form",
    "generate_waterbomb_base",
    "generate_simple_star",
    "ValidationReport",
    "VertexReport",
    "validate_pattern",
    "render_svg",
    "save_svg",
]
