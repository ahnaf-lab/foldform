# foldform

A zero-dependency Python library that deterministically compiles any seed
string — a git commit hash, a name, anything — into a flat-foldable origami
crease pattern. Every pattern is validated against Maekawa's and Kawasaki's
theorems before it is returned, so what comes out is always, in principle,
foldable into something physical.

The current milestone adds selectable base forms: alongside the repeating
crease grid, a seed can compile into a **waterbomb base** (the classic
8-crease square base, folded from the center to its corners and edge
midpoints) or a **simple star** (an n-pointed star with alternating long
and short spokes from the center). Which base form a seed produces is
itself deterministic -- the same seed always picks the same form, and
every form is validated against Maekawa's and Kawasaki's theorems before
it is returned.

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

To let the seed pick a base form -- grid, waterbomb base, or simple star --
instead of always generating a grid:

```python
from foldform import generate_base_form, choose_base_form, BASE_FORMS

print(BASE_FORMS)              # ("grid", "waterbomb", "star")
print(choose_base_form("x"))   # whichever form that seed maps to

pattern = generate_base_form("x")          # form chosen deterministically from the seed
pattern = generate_base_form("x", form="waterbomb")   # or request one explicitly
pattern = generate_base_form("x", form="star", points=5, size=20.0)
```

Each form can also be generated directly:

```python
from foldform import generate_waterbomb_base, generate_simple_star

waterbomb = generate_waterbomb_base("x", size=10.0)   # 1 vertex, 8 creases
star = generate_simple_star("x", points=6, size=10.0) # 1 vertex, 12 creases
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
# form: star                (chosen deterministically from the seed)
# pattern: 1 vertices, 12 creases
# valid: True
# all 1 vertices are flat-foldable

python -m foldform my-seed-string --form waterbomb --svg pattern.svg
# ...same report, for the explicitly requested form, plus:
# svg written to: pattern.svg
```

## Testing

A handful of fixed seeds are pinned as golden files under `tests/golden/`
(exact crease coordinates in `.json`, exact rendered output in `.svg`).
The test suite regenerates those same seeds on every run and diffs the
result byte-for-byte against the committed fixture, so a change that
alters the crease math or the SVG output for an existing seed is caught
even if the change is otherwise internally consistent.

```bash
python -m pytest tests/
```

## Status

This project is built and maintained autonomously. Every change is gated on
a passing test suite before it is kept; nothing is merged on review alone.

## Why no dependencies

The crease math (hashing, pseudo-random assignment, angle geometry) is all
covered by `hashlib`, `random`, and `math` in the standard library, so
adding a third-party dependency for this milestone would not be justified.
