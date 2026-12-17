"""Print-ready SVG rendering of crease patterns.

Mountain and valley creases are drawn with distinct stroke colors and
dash patterns -- the convention most paper-folding diagrams use -- and
the outer grid boundary is drawn as a solid cut line, so the SVG can be
printed, cut along the boundary, and folded along the dashed creases
without needing a separate legend.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

from .grid import CreasePattern

_MOUNTAIN_COLOR = "#c92a2a"
_VALLEY_COLOR = "#1864ab"
_CUT_COLOR = "#000000"

_MOUNTAIN_DASH = "6,3"
_VALLEY_DASH = "1,3"


def _fmt(value: float) -> str:
    """Format a coordinate with fixed precision so output is byte-identical across runs."""
    return f"{value:.3f}"


def render_svg(
    pattern: CreasePattern,
    margin: float = 10.0,
    stroke_width: float = 0.3,
) -> str:
    """Render a crease pattern as a deterministic, print-ready SVG document.

    The outer grid boundary is drawn as a solid black cut line; mountain
    creases are dashed red, valley creases are dash-dot blue, matching
    common paper-folding diagram conventions. Rendering the same pattern
    twice always produces byte-identical output, since every coordinate
    comes from the pattern's own (deterministic) vertex data.
    """
    if margin < 0:
        raise ValueError("margin must not be negative")
    if stroke_width <= 0:
        raise ValueError("stroke_width must be positive")

    sheet_width = pattern.cols * pattern.cell_size
    sheet_height = pattern.rows * pattern.cell_size
    width = sheet_width + 2 * margin
    height = sheet_height + 2 * margin

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{_fmt(width)}mm" '
        f'height="{_fmt(height)}mm" viewBox="0 0 {_fmt(width)} {_fmt(height)}">',
        f'  <title>foldform crease pattern ({escape(pattern.seed)})</title>',
        f'  <rect class="cut" x="{_fmt(margin)}" y="{_fmt(margin)}" '
        f'width="{_fmt(sheet_width)}" height="{_fmt(sheet_height)}" '
        f'fill="none" stroke="{_CUT_COLOR}" stroke-width="{_fmt(stroke_width * 2)}"/>',
    ]

    for crease in pattern.creases:
        x1 = _fmt(crease.start.x + margin)
        y1 = _fmt(crease.start.y + margin)
        x2 = _fmt(crease.end.x + margin)
        y2 = _fmt(crease.end.y + margin)
        if crease.fold == "M":
            color, dash, kind = _MOUNTAIN_COLOR, _MOUNTAIN_DASH, "mountain"
        else:
            color, dash, kind = _VALLEY_COLOR, _VALLEY_DASH, "valley"
        lines.append(
            f'  <line class="crease {kind}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{_fmt(stroke_width)}" '
            f'stroke-dasharray="{dash}" stroke-linecap="round"/>'
        )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def save_svg(pattern: CreasePattern, path: str, **kwargs) -> str:
    """Render `pattern` to SVG and write it to `path`. Returns the SVG text."""
    svg = render_svg(pattern, **kwargs)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(svg)
    return svg
