# Fixes to the 2D notebook's figures and steps

**Status:** proposed — needs go-ahead

**Priority:** 3

**Difficulty:** 5

## BLUF

Ten fixes to `notebooks/everything-in-2d.py` and its figures (William Emerison Six
<billsix@gmail.com>, 2026-12-26): earlier and clearer pictures, less crowded ones, one
stray float and the three-turn rotation. Done means each item below is built, its figure
has been looked at as a PNG, and `make format` passes.

## Context (read first)

- Figures: `src/gacalc/epixscene/figures/everything_in_2d.py`, and the `difference`
  figure in `figures/vector_addition.py` (other notebooks may draw it: check before
  changing it) and `rotated` in `figures/bootstrap_projection.py` (the same).
- One `values` list near the top of the notebook (`a = (2, 1)`, `b = (1, 2)`,
  `x = (2, 3)`, `theta = pi/3`) feeds nearly every figure, so a changed value changes
  them all: render and look at every figure, not only the one complained about.
- Teaching rules: `tasks/reference/demo-and-book-notebooks.md`,
  `tasks/reference/book-notebook-teaching-style.md`.

## Items

01. **Plot `a` where it first appears, and `b` the same.** The plot values move above
    the cells for `a` and `b`, and each of those cells gets a figure.
02. **Scalar multiples, a second picture.** Keep the current one, then draw it again as
    a relative number line along `a`: an arrow for `1 * a`, and ticks at -3, -2, -1, 0,
    1, 2, 3.
03. **`f(x) = 2 * x` on the space spanned by `a` and `b`**, showing that the two vectors
    make a relative graph paper.
04. **Subtraction figure.** Label the dashed arrow (tip of `b` to tip of `a`) `a - b`,
    and add an arrow from the tip of `a` to the tip of `a - b`, labelled `-1 * b`.
05. **The `1.0 *` in an output.** It is the cell `inverse(f)(f(x_on_line))` (found
    2026-12-26 by running the cells). `transforms.uniform_scale`'s inverse multiplies by
    `1.0 / m`. Make the inverse exact when `m` is an integer or symbolic and keep float
    in, float out; test it; `CHANGELOG.md`.
06. **Rotate from `a` to `b` in three turns**, as
    `book/docs/proof-rotate-from-a-to-b.rst` does: turn `a` onto `e_1`, turn `e_1` onto
    `b'` (`b` as it lies after that turn), undo the first turn. The notebook has only
    the two-turn composition. "Two rotations give the same result in either order" comes
    too early: condense it, or move it to where the three turns need it.
07. **`projection_figures.rotated`:** `a` and `x'` are nearly on top of each other.
08. **Reflection, a second picture:** the reflection as `2 * proj_a(x) - x`. True in 2D:
    `GacalcProofs.G2.reflectVec_eq` in `proofs/GacalcProofs/Reflect.lean`.
09. **`figures.shadows`:** the vectors are too close together.
10. **`figures.half_turns`:** the same, more so: `a` and `b` are only 37° apart.

For 7, 9 and 10 the maintainer suggested other values, perhaps a vector in the second
quadrant.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-26)

- **Crowded figures:** the shared `x` moves to `(-1, 3)`; the half-turn figure gets its
  own pair, `a = (2, 1)` and `b = (-3, 2)`. The shared `a` and `b` stay.
- **Rotation from `a` to `b`: the three turns only.** The two-turn composition goes, in
  the code, the prose and the figures. `a` and `b` move relative to each other, so no
  step may leave `b` where it was, measured against the natural basis, while the plane
  has turned: the first turn carries `a`, `b` and `x` together, to `a'`, `b'` and `x'`.
  This replaces the earlier request for a composition of two functions.
- **`f(x) = 2 * x`:** one sheet of graph paper spanned by `a` and `b`, with `x` and
  `2 * x` counted on it (the agent's recommendation).
