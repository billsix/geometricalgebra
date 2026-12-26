# Proof pages state the condition their claims need

**Done:** 2026-12-26, on branch `review-2026-12-26-follow-up-tasks`. Approved by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §3.4 F13

Several pages claimed a result for "every" vector where the construction fails for some.
Each excluded case was run in the container first; each page now states its condition in
the sentence that makes the claim and says what happens outside it.

## What each excluded case does

| Case | In gacalc |
| -- | -- |
| step 1 of the 3D projection or cross product, `a` along `e_3` | `rotation_from_to` raises `ValueError` (zero shadow) |
| the cross product's step 3, `b` parallel to `a` | the same `ValueError` |
| the dual of `a ∧ b` for a parallel pair | the zero vector; `cosine` then raises `ValueError` |
| `versor_from_vectors` for opposite vectors | the zero versor; applying the rotation raises `ZeroDivisionError` |
| the inverse of a zero vector | `ZeroDivisionError` |
| the zero vector rotated in the plane | the zero vector |

## What changed

- `notebooks/proof-projection-3d.py` and `book/docs/proof-projection-3d.rst`: the claim
  is for `a` not along `e_3`; when it is, step 1 is skipped and step 2 alone brings `a`
  onto the axis. The Lean proof does the same: `xyCos` and `xySin` in
  `proofs/GacalcProofs/NaturalBasis.lean` take the identity turn for a zero shadow, so
  `projectNB_eq_proj` needs only a nonzero `b`.
- `notebooks/proof-cross.py` and `book/docs/proof-cross.rst`: the same for step 1, and
  step 3 says a parallel `b` has nothing to turn and a zero cross product.
  `cross_via_reduction_of_vectors` carries the matching hypotheses (`xyMagnitude a ≠ 0`,
  `magnitude a ≠ 0`, `j ≠ 0`).
- `book/docs/proof-rotate.rst`: the derivation is for a nonzero `x`; the zero vector
  stays put, and the final formula, which has no division, gives that.
- `notebooks/dual-3d.py`: the two cosines need `a` and `b` not parallel.
- `notebooks/reference-rotation.py`: `R = b * a + |a| * |b|` is for vectors that are not
  opposite; `notebooks/reference-inverse.py` says "unless it is zero".
- The three leads were read. `notebooks/angle-in-any-dimension.py` now says its equality
  needs a nonzero `a`; `notebooks/reflection-3d.py`'s checks are for a plane that is not
  zero; `notebooks/projection-rejection-3d.py` makes no "every" claim and was left. The
  2D pages `proof-projection.py` and `reflection.py` say "every nonzero `a`" in their
  check headings.

## Found on the way, not fixed here

`a.projected_onto(a ^ b)` for a parallel pair (a zero bivector) returns the zero vector
instead of raising, while `reflected_across` raises. It belongs with the guards of
`tasks/archive/2026/12/26/rotation-factories-and-guards-on-degenerate-input.md`.

## Checked

Only prose changed; no cell's code did. The format gate passed (it type-checks the
notebooks and checks their prose width). `make docs` was not run for this task alone:
two book pages changed, and the book is built once after the batch's book tasks.
