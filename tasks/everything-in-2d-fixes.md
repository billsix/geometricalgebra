# Fixes to the 2D notebook's figures and steps

**Status:** proposed — needs go-ahead and answers to the open questions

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

## Open questions

1. For the crowded figures (items 7, 9, 10): move the shared `x` to `(-1, 3)` in the
   second quadrant, and give the half-turn figure its own wider pair, `a = (2, 1)` and
   `b = (-3, 2)`, leaving the shared `a` and `b` alone (recommended)? Changing the
   shared `b` instead changes every figure in the notebook.
2. Item 6: should the three turns be shown first and then shown equal to the two-turn
   composition (recommended), or should they replace the two-turn composition?
3. Item 3: one sheet of graph paper spanned by `a` and `b`, with a point `x` and `2 * x`
   counted on it (recommended), or two sheets side by side, the original and the one `f`
   stretches?
