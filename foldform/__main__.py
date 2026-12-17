"""Command-line entry point: python -m foldform <seed> [rows] [cols]"""

from __future__ import annotations

import sys
from typing import List, Optional

from .grid import generate_crease_pattern


def main(argv: Optional[List[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: python -m foldform <seed> [rows] [cols]", file=sys.stderr)
        return 1

    seed = argv[0]
    rows = int(argv[1]) if len(argv) > 1 else 5
    cols = int(argv[2]) if len(argv) > 2 else 5

    pattern = generate_crease_pattern(seed, rows=rows, cols=cols)
    report = pattern.validate()
    print(f"seed: {seed}")
    print(
        f"grid: {pattern.rows}x{pattern.cols} "
        f"({len(pattern.vertices)} vertices, {len(pattern.creases)} creases)"
    )
    print(f"valid: {report.is_valid}")
    print(report.summary())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
