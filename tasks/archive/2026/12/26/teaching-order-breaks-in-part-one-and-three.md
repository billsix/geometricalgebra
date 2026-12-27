# Pages use only what the teaching order has given them

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.2 F14

A few notebooks used the dot product or gacalc's product-based projection before the
teaching order (`tasks/reference/teaching-order-and-dependencies.md`) allows, and some
cited the wrong page for where an idea came from.

## What changed

- **`notebooks/proof-projection.py`** no longer writes a dot product in its
  construction: the first coordinate of the turned `x` is
  `(x_1 * a_1 + x_2 * a_2) / |a|`, and the comparison at the end names
  `x.projected_onto(a)` as the library's own route instead of giving its formula.
- **The bootstrap lead was true.** `notebooks/bootstrap-product.py` (Step 4) built its
  dot and wedge from `b.projected_onto(a)` and `b.rejected_away_from(a)`, which gacalc
  computes with the geometric product, the thing Step 4 is building. Two new cells after
  `measured` build the projection and rejection the way Step 2 does: each coordinate of
  the turned vector, turned back by the angle of `a` with Step 1's `rotate`. The
  figure's foot, `along` and `across` use them. The Step 2 values equal gacalc's for
  symbolic `a` and `b` (checked in the container), so no output changed.
  `notebooks/bootstrap-rotation-from-projection.py`'s figure foot is built the same way.
- **Citations:** `notebooks/dual.py` and `notebooks/defining-g2.py` credit the turn by
  multiplying with `e_1 * e_2` to *The Geometric Product* (they said *Rotate*);
  `notebooks/orthogonal.py` cites *Proof: Rotate* (it named a page that does not exist)
  and credits the projection split to *Projection*.
- **`book/docs/proof-rotate.rst`** says "The chapter `geometric-product` notices", not
  "The next chapter".

## Left as it is

`bootstrap-product.py`'s last section, "Measured the other way", still calls
`a.projected_onto(b)`: it sits under "Checks", where the notebook compares its results
with gacalc's.

`plotting-a-table`'s dot product and `orthogonal.rst`'s credit belong to
`tasks/book-plot-a-table-after-the-quarter-turn.md`.

## Checked

The six edited notebooks ran start to finish in the container;
`basedpyright notebooks/`: 0 errors; the format gate passed. One book page changed by
three words; `make docs` runs once after the batch's book tasks.
