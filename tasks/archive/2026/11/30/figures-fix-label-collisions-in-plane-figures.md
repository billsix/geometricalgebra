# Fix the label collisions in the live plane figures

**Done:** 2026-11-30, asked for the same day by William Emerison Six <billsix@gmail.com>

**Source:** the findings of
`tasks/archive/2026/11/30/figures-coordinate-grid-and-unit-circle-in-the-plane.md`

## What was asked

In several live plane figures one label was drawn on top of another, usually a result's
label on a basis vector's label. The archived grid task listed five; a second look at
the contact sheets found five more of the same kind. Done meant that in each figure
below every label could be read, that `make format`, `make check-notebooks` and
`make docs` passed, and that a contact sheet of the changed figures had been looked at.

## Background

- The figures are drawn in the notebooks with `arrow(...)` and `note(...)` from
  `src/gacalc/epixscene/frame_scene.py` (re-exported by `bootstrap_live`). Both take
  `offset=Point(x=, y=)` in points and `align=LabelPos.<side>`; moving a label is a
  change to those two arguments. Example: `notebooks/proof-reciprocal-frame.py`, first
  figure, where `a^1` was moved below its arrowhead.
- The basis labels `e_1` and `e_2` come from `scene2d.basis_vectors` and sit just below
  the tip of `e_1` and just left of the tip of `e_2`. Most collisions are a label placed
  at an arrow that ends near `(1, 0)` or `(0, 1)`.
- The figures fit their box to the plot values, so a label that is clear at today's
  values can collide after a reader changes them. Fix the picture at the committed
  values; do not try to make placement automatic in this task.
- To see every figure at once: build the book, then montage the images each
  `book/docs/_build/html/notebooks/*.html` page references (`_images/<64 hex>.png`, in
  page order) with ImageMagick `montage -label`. `<notebook>#<n>` below is the n-th
  figure on that page.
- Figure rules: `tasks/reference/book-and-docs-pipeline.md`, "Figure conventions".

## The collisions (seen 2026-11-30)

Listed in the archived task:

1. `orthogonal#1`: the `proj_b(a)` label is on the `b` label, and `rej_b(a)` touches
   `e_2`.
2. `reflection#4`: the `proj_b(a)` label is on the `e_2` label.
3. `rotation-from-vectors#1`: the `a-hat * R = b-hat` label runs through the `e_2`
   label.
4. `rotation-from-vectors#2`: the `v` label is on the `e_1` label.
5. `bootstrap-projection#3`: the `x * e_1` label is on the `e_1` label.

Found on the second look:

06. `proof-projection#3`: `x * e_1` touches `e_1` (the same figure as 5, in the proof
    notebook).
07. `product-from-projection#1`: the `x` label is on the `e_1` label.
08. `bootstrap-rotation#2`: the `cos(theta) * v` label is on the `e_1` label.
09. `bootstrap-rotation-from-projection#2`: the `cos(theta) * v` label is on the `e_2`
    label.
10. `projection#1`: the `proj_a(b)` label touches the `e_1` label.

## What was done

All ten labels were moved with `offset` and `align` (in two cases by anchoring the label
at a different point of its arrow); each has a comment saying what it is kept clear of.
No figure needed `basis=False`.

| Figure | What moved |
| -- | -- |
| `orthogonal#1` | `proj_b(a)` from the tip to under the far half of the projection; `rej_b(a)` to the left of its tip. Both labels now use `\operatorname`. |
| `reflection#4` | `proj_b(a)` from above the projection to the right of its tip, under the mirror line. |
| `rotation-from-vectors#1` | `a-hat * R = b-hat` from the left of the tip to its right. |
| `rotation-from-vectors#2` | `v` from below its tip to above it. |
| `bootstrap-projection#3`, `proof-projection#3` | `x * e_1` from below the leg to above it, inside the triangle. |
| `product-from-projection#1` | `x` from below the leg to above it. |
| `bootstrap-rotation#2` | `cos(theta) * v` from under the middle of the green arrow to its tip. |
| `bootstrap-rotation-from-projection#2` | `cos(theta) * v` lower and further right. |
| `projection#1` | `proj_a(b)` from under the middle of the projection to under its tip. |

- One second pass: in `orthogonal#1` the first placement of `proj_b(a)` landed on the
  `e_1` label.
- In `bootstrap-rotation-from-projection#2` the `cos(theta) * v` label still crosses the
  vertical axis line; it no longer touches another label.
- Checked: the nine notebooks format, lint, type-check and execute; all ten figures were
  looked at. The gates and the book build were run once for the whole batch of four
  tasks.

## Options considered and what was decided

- **Which label moves?** The result's label, not the basis label: the basis labels are
  drawn by one shared function and sit in the same place in every figure. Moving them
  per figure was not considered further.
- **Automatic placement** (a label that avoids others whatever the plot values) was set
  aside: it is a different, larger piece of work, and the collisions here are fixed by
  two arguments each.
- **Scope:** the maintainer asked for the five collisions the archived task listed; the
  second look found five more of the same kind. Options: (a) fix all ten, so the pass is
  done once, **chosen** (William Emerison Six <billsix@gmail.com>, 2026-11-30); (b) only
  the five first listed, rejected.
