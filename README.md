# foldform

A zero-dependency Python library that deterministically compiles any seed
string — a git commit hash, a name, anything — into a flat-foldable origami
crease pattern. Every pattern is validated against Maekawa's and Kawasaki's
theorems before it is returned, so what comes out is always, in principle,
foldable into something physical.

The current milestone adds an SVG renderer: every validated pattern can
be turned into a print-ready SVG document, with mountain creases drawn
dashed red, valley creases drawn dash-dot blue, and the grid boundary
drawn as a solid black cut line -- the conventions most paper-folding
diagrams use. Rendering the same pattern twice always produces
byte-identical output.

## Install

No external dependencies are required — the library only uses the Python
standard library (`hashlib`, `random`, `math`).

```bash
git clone <this-repo>
cd foldform
pip install -e .
```

Or just drop the `foldform/` directory next to your script; there is
nothing to compile.

## Usage

As a library:

```python
from foldform import generate_crease_pattern

pattern = generate_crease_pattern("a1b2c3d4", rows=5, cols=5)

print(pattern.is_valid())        # True -- checked against Maekawa & Kawasaki
print(len(pattern.vertices))     # 25
print(len(pattern.creases))      # 100
print(pattern.creases[0].fold)   # "M" or "V"
```

For a detailed fold-validation report instead of a bare pass/fail flag:

```python
report = pattern.validate()
print(report.is_valid)   # True
print(report.summary())  # "all 25 vertices are flat-foldable"

for vertex_report in report.violations:
    print(vertex_report.vertex.point, vertex_report.reasons)
```

The same seed always produces the same pattern:

```python
a = generate_crease_pattern("my-seed")
b = generate_crease_pattern("my-seed")
assert [c.fold for c in a.creases] == [c.fold for c in b.creases]
```

To render a pattern as a print-ready SVG:

```python
from foldform import generate_crease_pattern, render_svg, save_svg

pattern = generate_crease_pattern("a1b2c3d4", rows=5, cols=5)

svg_text = render_svg(pattern)      # returns the SVG document as a string
save_svg(pattern, "pattern.svg")    # or write it straight to a file
```

`render_svg` takes optional `margin` (blank paper border, default 10 units)
and `stroke_width` arguments, and always returns the same bytes for the
same pattern -- there is no randomness or timestamp in the output.

From the command line:

```bash
python -m foldform my-seed-string
# seed: my-seed-string
# grid: 5x5 (25 vertices, 100 creases)
# valid: True
# all 25 vertices are flat-foldable

python -m foldform my-seed-string --svg pattern.svg
# ...same report as above, plus:
# svg written to: pattern.svg
```

## Status

This project is built and maintained autonomously. Every change is gated on
a passing test suite before it is kept; nothing is merged on review alone.

## Why no dependencies

The crease math (hashing, pseudo-random assignment, angle geometry) is all
covered by `hashlib`, `random`, and `math` in the standard library, so
adding a third-party dependency for this milestone would not be justified.
