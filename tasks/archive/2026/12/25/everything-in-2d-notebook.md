# One notebook with everything taught in 2D

**Status:** done 2026-12-25, on the branch `everything-in-2d`.

`notebooks/everything-in-2d.py` tells the whole 2D story in one notebook, with about one
short sentence per cell and a figure for each step
(`src/gacalc/epixscene/figures/everything_in_2d.py`, plus figures reused from the book's
notebooks). It is the maintainer's own reference and stands alone: `book/docs/conf.py`
leaves it out of the book, and `notebooks/README.md` lists it.

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-25)

- **The order:** vectors; project onto and reject from `e_1`, then `e_2`; the quarter
  turn; rotate `e_1` to `a`; rotate `a` to `b`; project, reject and reflect for any `a`;
  the geometric product, its dot and wedge, and the rules for `e_1` and `e_2`; the same
  operations again as products, rejection included; frames; orthogonalizing; a point's
  coordinates in a frame; the dual.
- **Coordinates in a frame** use one method, the last coordinate first. QR and the
  reciprocal frame were left out.
- **Symbolic throughout,** with one cell of plot values that the reader changes. No two
  of `a`, `b` and `x` may lie on one line: a figure then has no right angle to draw and
  raises `ZeroDivisionError`.
- **Each step builds on the last.** Only the projection onto `e_1` reads a coefficient.
  The rejection is `x` minus that projection, and later numbers come from the
  projections through `transforms.coordinate_along`.
- **The dual is given by its formula,** `a * I^-1`, then shown perpendicular to `a`: by
  associativity `a * (a * I^-1) = |a|^2 * I^-1`, whose grade-0 part is 0, so the cosine
  of the angle is 0.

## Orthogonalizing, compared

`b - proj_a(b)`, rotating to `e_1` to drop the first coordinate, and `a^-1 * (a ^ b)`
are equal. `a * (a ^ b)` is `|a|^2` times longer. The quarter turn of `a` lies on the
same line but ignores `b`'s side and length. Keeping `b` instead of `a` gives a
different pair.

## Verification

- The notebook ran from start to finish at two sets of plot values, and every difference
  it shows cancels. With the second set some figure labels crowd each other; the
  geometry is right.
- The format gate and the everyday tests passed in the full image, the one with ePiX.
- The book was not rebuilt.
