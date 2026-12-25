# One notebook with everything taught in 2D

**Status:** in progress

**Priority:** 2

**Difficulty:** 5

**Created:** 2026-12-25 (William Emerison Six <billsix@gmail.com>)

## BLUF

Write `notebooks/everything-in-2d.py`: the whole 2D story in one notebook, from
precalculus to frames, with as little prose as possible and a plot for each idea. It is
the maintainer's own reference, so it stands alone: no book page, and the six Part III
notebooks stay as they are. Done = it runs top to bottom, every check cancels, every
figure has been looked at, and the format and notebook gates pass.

## Context

- Nearest existing material: `notebooks/bootstrap-*.py` (rotation, projection, product;
  no frames), `notebooks/frame-qr-2d.py` (frames, in Part II),
  `notebooks/orthogonal.py`.
- Rules: `tasks/reference/book-notebook-teaching-style.md` ("Symbolic notebooks"),
  `tasks/reference/teaching-order-and-dependencies.md` (use only what came before).
- Figures: a module in `src/gacalc/epixscene/figures/`, one function per figure, each
  taking the symbolic vectors and `values`, built on `scene_around`
  (`src/gacalc/epixscene/bootstrap_live.py`), which sizes itself to the vectors.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-25)

1. The order below, with the additions marked (+).

2. Standalone, for the maintainer's reference.

3. Coordinates in a frame by one method, the last coordinate first. No QR, no reciprocal
   frame.

4. Reflection stays, and so does rejection wherever projection appears; the products
   section covers projection **and rejection**.

5. Symbolic throughout. One cell of plot values that the reader changes, bound as in the
   other notebooks (`values_for`, `at_values`).

6. About one short sentence per cell. No proofs, no Lean names.

7. The dual is included, given just by its formula, `a * I^-1`, then shown to be
   orthogonal to `a` with associativity, the grade-0 part of the product, and the
   cosine: all come to 0.

8. Build on what the student has learned: the quarter turn and later steps take their
   numbers from the base projections, not from reading coefficients. Only the projection
   onto `e_1` reads one; the rejection is `x` minus that projection.

Agent's choice, easy to reverse: the notebook is left out of the book
(`exclude_patterns` in `book/docs/conf.py`) and listed in `notebooks/README.md`.

## The flow

01. Vectors: coordinates, adding, scaling, length.
02. Project onto and reject from `e_1`, then `e_2`.
03. (+) The quarter turn: `e_1` to `e_2`, `e_2` to `-e_1`.
04. Rotate `e_1` to `a`, and back.
05. Rotate `a` to `b`, through `e_1`.
06. Project, reject and reflect for any `a`: rotate to `e_1`, do it there, rotate back.
07. The geometric product from how far `b` reaches along and across `a`; dot and wedge;
    (+) the rules for `e_1` and `e_2`, distributing, and grouping.
08. (+) Projection, rejection, reflection and rotation again, as products.
09. Frame: two vectors with `a ^ b` not zero.
10. Orthogonalizing several ways, on one plot.
11. (+) A point's coordinates in a frame.
12. The dual, and why it is orthogonal.

## Formulas confirmed symbolically before writing (gacalc, 2026-12-25)

- `R_{e_1}^a(x) = (x_1 * a + x_2 * quarter(a)) / |a|`; its inverse carries `a` to `e_1`.
- With `b' = R_a^{e_1}(b)`: `a * b = |a| * (b'_1 + b'_2 * e_1 * e_2)`.
- `e_2 * x = x_2 - x_1 * e_1 * e_2`: across `e_2`, measured along its quarter turn
  `-e_1`, is `-x_1`.
- `proj = (x . a) * a^-1`, `rej = (x ^ a) * a^-1`, `ref = a * x * a^-1`, and
  `R_a^b(x) = x * a * b / (|a| * |b|)`.
- Orthogonalizing: `b - proj_a(b)`; rotate to `e_1`, drop the first coordinate, rotate
  back; and `a^-1 * (a ^ b)` are all equal. `a * (a ^ b)` is `|a|^2` times longer. The
  rejection is (signed area `/ |a|^2`) times the quarter turn of `a`, so the bare
  quarter turn gives the same line and drops `b`'s side and length.
