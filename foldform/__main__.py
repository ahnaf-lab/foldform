"""Command-line entry point: python -m foldform <seed> [rows] [cols] [--svg PATH]"""

from __future__ import annotations

import argparse
from typing import List, Optional

from .grid import generate_crease_pattern
from .render import save_svg


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="foldform",
        description="Compile a seed string into a validated flat-foldable crease pattern.",
    )
    parser.add_argument("seed", help="any string; the same seed always produces the same pattern")
    parser.add_argument("rows", nargs="?", type=int, default=5)
    parser.add_argument("cols", nargs="?", type=int, default=5)
    parser.add_argument(
        "--svg",
        metavar="PATH",
        help="write a print-ready SVG rendering of the pattern to PATH",
    )
    args = parser.parse_args(argv)

    pattern = generate_crease_pattern(args.seed, rows=args.rows, cols=args.cols)
    report = pattern.validate()
    print(f"seed: {args.seed}")
    print(
        f"grid: {pattern.rows}x{pattern.cols} "
        f"({len(pattern.vertices)} vertices, {len(pattern.creases)} creases)"
    )
    print(f"valid: {report.is_valid}")
    print(report.summary())

    if args.svg:
        save_svg(pattern, args.svg)
        print(f"svg written to: {args.svg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
