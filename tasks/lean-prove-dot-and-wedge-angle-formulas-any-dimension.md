# Prove `a · b = |a| * |b| * cos(θ)` and `|a ∧ b| = |a| * |b| * sin(θ)`, in any dimension

**Done:** 2026-12-19 (William Emerison Six <billsix@gmail.com>). Created 2026-11-22.
Done as part of `tasks/lean-general-gn-product-and-hestenes-dot-wedge.md`, whose record
lists the files, the gates and what was left out; the archive move of both is owed until
the work is committed.

## What was asked (2026-11-22, the maintainer's words)

> is there a task for making proofs for gn? like the dot product for vectors being
> |a||b| cos(theta) and |wedge product| = |a||b|sin(theta)? how would you even go about
> representing arbitrary dimension vectors?

> so I defined them that way because of the hestenes book, but if we can prove it, I'd
> like to. make a task for it, but don't start it yet

## What was done

In the Lean proofs the cosine and sine of the angle between two vectors were defined as
`dot a b / (|a| * |b|)` and `|a ∧ b| / (|a| * |b|)`, following Hestenes, so the two
formulas held by definition. Now the angle has a definition that mentions neither
product, the right triangle (`IsAngleBetween` in `proofs/GacalcProofs/GnAngle.lean`),
and both formulas are theorems for every `n`: `dot_eq_magnitude_mul_cos` and
`magnitude_wedge_eq_magnitude_mul_sin`. `cos_between` and `sin_between` keep their
Hestenes definitions, and `cos_between_toG2`, `sin_between_toG2` and the two for `G3`
(`proofs/GacalcProofs/GnG2G3.lean`) say they are the cosine and sine of the triangle's
angle.

This task planned a small model, a vector as `Fin n → ℝ` with only the wedge of two
vectors. The work used the full 𝒢ₙ instead, because the general product turned out to be
short. Of the two questions this task left open, both took option (a): the right
triangle, and perpendicular as the Pythagorean condition `|a + r|² = |a|² + |r|²`
(`Perp`, with `perp_iff_dot_eq_zero`).

The book page is `book/docs/angle-in-any-dimension.rst`, its notebook
`notebooks/angle-in-any-dimension.py`, and the test `tests/test_angle_any_dimension.py`.

## Not done

"`θ = 0` or `π` exactly when the vectors are parallel" and "`θ = π/2` exactly when
`a · b = 0`" are not stated as theorems, and the triangle angle is not tied to the
turning angle `|β − α|` of `Rotation2D.lean`'s `uvec`.
