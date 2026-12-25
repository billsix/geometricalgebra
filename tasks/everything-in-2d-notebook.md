# One notebook with everything taught in 2D

**Status:** reopened 2026-12-25. The first version is done; the second pass below is not
started and waits for `tasks/evaluate-everything-in-2d-plan.md`.

**Priority:** 2

**Difficulty:** 6

## BLUF

`notebooks/everything-in-2d.py` tells the whole 2D story with few words. The second pass
makes it the CliffsNotes version: someone who already knows the material finds in it
everything they need to understand 2D, with a plot for most things and a quick proof of
every claim. Done means every row of "What each step has and needs" is settled, the
notebook runs at two sets of plot values, and the maintainer has read it and agrees.

## What the maintainer asked for (William Emerison Six <billsix@gmail.com>, 2026-12-25)

> I want plots for more things, most things. like, as a first example, scalar vector
> multiplication. I want quick math proofs of everything too. I basically want this
> notebook for 2d to be the cliffs notes version - if a person already knows the
> material, that it has everything a person needs to understand, and every proof.

- **Plots for most things**, scaling a vector first.
- **A quick proof of everything.** This replaces the first version's rule of no proofs.
- **The reader already knows the material** and is reviewing it.

## Context

Read first: the notebook; its figures in
`src/gacalc/epixscene/figures/everything_in_2d.py`; `notebooks/README.md`; and
`tasks/reference/demo-and-book-notebooks.md`.

The first version is on the branch `everything-in-2d`. It is the maintainer's own
reference and stands alone: `book/docs/conf.py` leaves it out of the book.

### Decisions from the first version that still hold

- **The order:** vectors; project onto and reject from `e_1`, then `e_2`; the quarter
  turn; rotate `e_1` to `a`; rotate `a` to `b`; project, reject and reflect for any `a`;
  the geometric product, its dot and wedge, and the rules for `e_1` and `e_2`; the same
  operations again as products, rejection included; frames; orthogonalizing; a point's
  coordinates in a frame; the dual. It starts from precalculus.
- **Few words of explanation.** The first version kept to about one short sentence per
  cell. A proof adds lines of math, not paragraphs.
- **Coordinates in a frame** use one method, the last coordinate first. QR and the
  reciprocal frame stay out.
- **Symbolic throughout,** with one cell of plot values that the reader changes. No two
  of `a`, `b` and `x` may lie on one line: a figure then has no right angle to draw and
  raises `ZeroDivisionError`.
- **Each step builds on the last.** Only the projection onto `e_1` reads a coefficient.
  The rejection is `x` minus that projection, and later numbers come from the
  projections through `transforms.coordinate_along`. Proofs should build the same way:
  use only what the notebook has already shown.
- **The dual is given by its formula,** `a * I^-1`, then proved perpendicular to `a` by
  associativity and the grade-0 part.

## What each step has and needs

"Checked" means gacalc subtracts the two sides with symbols and every term cancels
(`show_difference`). That holds for all values, but does not say why. The proof ideas
are proposals, not yet reviewed.

| Step | Plot now | Proof now | To add: plot | To add: proof idea |
| -- | -- | -- | -- | -- |
| Add | yes | none | none | order and grouping do not matter: true of each coordinate |
| Scale | none | none | `a`, `2 * a`, a fraction and a negative multiple on one line | `abs(k * a) = abs(k) * abs(a)`, and scaling distributes over adding |
| Length | none | "by Pythagoras" | the right triangle on `a`'s two steps | Pythagoras, assumed or proved (question 2) |
| Project onto and reject from `e_1`, `e_2` | yes | sum only | none | projecting twice changes nothing; the parts are perpendicular |
| Quarter turn | yes | twice is a half turn, computed | the half turn | keeps lengths, and is linear |
| Rotate `e_1` to `a` | yes | turning back computed for `a` only | the turn back | keeps lengths, by Pythagoras; the inverse undoes it for every `x` |
| Rotate `a` to `b` | yes | where `a` lands, computed | none | keeps lengths and angles, as a composition of two that do |
| Project onto and reject from `a` | yes | sum only | none | the parts are perpendicular, because rotation keeps the right angle |
| Reflect across `a` | yes | none | none | keeps lengths; twice changes nothing |
| Product, definition | yes | none | none | expand it to `(a_1 b_1 + a_2 b_2) + (a_1 b_2 - a_2 b_1) e_1 * e_2` by hand |
| Dot | none | none | the right angle case, and the projection it measures | `a . b = abs(a) * abs(b) * cos(theta)`; zero exactly when perpendicular |
| Wedge | none | none | the parallelogram, in both orders | base times height, `abs(a) * abs(b) * sin(theta)`; zero exactly when parallel; swapping flips the sign |
| Rules for `e_1` and `e_2` | none | computed | the unit square, each way round | put the unit vectors in the definition |
| Distributing | none | checked at the end | optional | the expanded definition is linear in each vector |
| Grouping | none | checked | none | check it on `e_1` and `e_2`, then distribute |
| `x * (e_1 * e_2)` | none | computed | `x` and its quarter turn | distribute, then the rules |
| Inverse | none | none | `a`, its inverse and the unit circle | `a * a = abs(a)^2`, so divide |
| Projection as a product | none | checked | optional, same picture as before | `x = x * a * a^-1`, split into dot and wedge |
| Rejection as a product | none | checked | optional | the wedge half of the same line |
| Reflection as a product | none | checked | optional | `a` commutes with the part along it and changes sign past the part across |
| Rotation as a product | none | checked | the turn by `cos(theta) + sin(theta) * e_1 * e_2` | `a * b` is `abs(a) * abs(b)` times that, and `x` times it turns `x` by `theta` |
| Frame | yes | none | none | `a ^ b != 0` gives every `x` exactly one `s` and `t` |
| Orthogonalizing | yes | checked, two ways of three | none | `a ^ b` equals `a` times the rejection, so multiply by `a^-1`, or by `a` for Hestenes' |
| Area unchanged | none | checked | the slanted cell sheared to the rectangle | `a ^ a = 0` removes the part along `a` |
| Coordinates in a frame | yes | rebuilt, checked | none | already derived step by step |
| Dual | yes | proved | none | none, but it uses `cos(theta)`, so the dot row must come first |

**A gap to close first:** the dual's proof uses the cosine formula, which the notebook
never states or proves before that point. The dot row fixes it.

## What can be reused

- **Figures** in `src/gacalc/epixscene/figures/`: `reference_magnitude.pythagoras`,
  `reference_dot_product.vectors`, `reference_wedge_product.plane`,
  `reference_inverse.plane`, `reference_rotation.plane`, `bootstrap_product.quarter`,
  `geometric_product.rotor` and `vector_addition.difference`. Look at
  `reference_scaling_translation.plane` for scaling; it also draws a translation, so
  scaling probably needs its own figure.
- **Proofs written out for readers:** `notebooks/proof-rotate.py`,
  `notebooks/proof-rotate-from-a-to-b.py`, `notebooks/proof-projection.py`,
  `notebooks/bootstrap-product.py`, `notebooks/bootstrap-projection-from-product.py` and
  `notebooks/bootstrap-rotation-from-product.py`.
- **Lean proofs** in `proofs/GacalcProofs/`, for the shape of an argument:
  `Bootstrap2D.lean` (`mul_proj_eq_dot`, `mul_reject_eq_wedge`),
  `StandardPosition2D.lean` (`rotPlane_preserves_dot`, `mul_eq_magnitude_smul_alignSP`),
  `RightTriangle.lean` (`proj_eq_magnitude_mul_cos`, `area_eq_base_mul_height`),
  `Predicates2D.lean` (`wedge_eq_zero_iff_parallel`, `dual_perp_dot`),
  `ReciprocalFrame2D.lean` (`hestenes_second`, `hestenes_inverse_second`),
  `Versor2D.lean` and `Reflect.lean`.
- **Displays** in `src/gacalc/nbdisplay.py`: `show_mult`, `show_difference`,
  `show_cancellation`.

## Open questions

1. Does a symbolic check count as a proof? Proposed: no. Each claim gets one to four
   lines saying why, and the check may follow it.
2. What may a proof assume? Proposed: arithmetic, Pythagoras, and sine and cosine from a
   right triangle. Everything else is proved in the notebook.
3. Should a proof name its Lean theorem? Proposed: no, as in the first version.

## Plan

1. `tasks/evaluate-everything-in-2d-plan.md`: a fresh reader checks this plan. The
   maintainer answers what it raises.
2. Figures, then proofs, in the notebook's order, a commit per group of steps.
3. Run the notebook from start to finish at two sets of plot values and look at every
   figure. It needs the full image, the one with ePiX.
4. `make format`, `make test`, `make check-notebooks`, then `make ci-local`.
5. The maintainer reads it. Then the done record and the archive move.

## Record of the first version (2026-12-25)

- **Orthogonalizing, compared.** `b - proj_a(b)`, rotating to `e_1` to drop the first
  coordinate, and `a^-1 * (a ^ b)` are equal. `a * (a ^ b)` is `|a|^2` times longer. The
  quarter turn of `a` lies on the same line but ignores `b`'s side and length. Keeping
  `b` instead of `a` gives a different pair.
- The notebook ran from start to finish at two sets of plot values, and every difference
  it shows cancels. With the second set some figure labels crowd each other; the
  geometry is right.
- The format gate and the everyday tests passed in the full image, and `make ci-local`
  passed with the full test suite and the Lean job skipped. The book was not rebuilt.
