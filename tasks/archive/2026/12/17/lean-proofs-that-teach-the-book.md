# Lean proofs that teach the book

**Completed:** 2026-12-17 (William Emerison Six <billsix@gmail.com>)

## What was done

The maintainer found Lean theorems that were true but furthered no understanding,
"borderline tautologies" that restated a definition. Every module of
`proofs/GacalcProofs/` was read against the book, and three things changed: the claims
the book makes without a theorem got one, good statements proved by expanding
coordinates were re-proved by the argument their page makes, and the two theorems that
only unfolded a definition were removed.

## The test for keeping a theorem

A theorem stays if **any one** of these holds:

1. It teaches something a page, notebook or docstring says, or could say.
2. It covers the behaviour of a gacalc method (the "Coverage map" in
   `tasks/reference/lean-ga-proof-architecture.md`).
3. It checks that the mathematics is right (the private oracle).
4. A theorem that stays uses it.

Only a theorem that fails all four is dropped. A trivial *proof* is not a reason:
`GacalcProofs.G2.expBivector_eq_fullAngleRotor` is `rfl`, and it states a fact the
exponential notebook teaches. (The maintainer: "those other things still count!!! the
api coverage still matters! […] don't prune too much!!")

## Decisions

William Emerison Six <billsix@gmail.com>, 2026-12-17, each on the agent's
recommendation:

1. The two `rVectorPart` bridges below were dropped.
2. A book page could gain a short Lean citation, and no other change to its prose.
3. The work started at once, with the sine, cosine and area theorems.

## New theorems

| Claim | Page | Theorem (file) |
| -- | -- | -- |
| The projection reaches `\|b\| * cos(θ)` along `a` | `product-from-projection.rst` | `proj_eq_magnitude_mul_cos`, 𝒢₂ and 𝒢₃ (`RightTriangle.lean`) |
| `sin(θ)` is the rejection's length over `\|b\|` | the same | `sin_between_eq_reject_div`, both (`RightTriangle.lean`) |
| Area is base times height | the same | `area_eq_base_mul_height`, both (`RightTriangle.lean`) |
| Volume is base area times height | none yet | `volume_eq_base_mul_height`, 𝒢₃ (`RightTriangle.lean`) |
| `h = \|b\| * a + \|a\| * b` makes equal angles with `a` and `b` | `bootstrap-rotation-from-product.rst` | `cos_between_bisector`, both (`RightTriangle.lean`) |
| In an orthogonal frame, coordinates are projections | `orthogonal.rst` | `eq_add_proj_of_perp`, 𝒢₂ (`RightTriangle.lean`) |
| Pythagoras for the two parts of a vector | `orthogonal.rst` | `normSq_eq_proj_add_reject`, 𝒢₂ (`NaturalBasis2D.lean`) and 𝒢₃ (`Projection3D.lean`) |
| Rotate, flip, rotate back = projection minus rejection | `reflection.rst` | `reflectVec_eq_align_flip`, 𝒢₂ (`Reflect.lean`) |
| `B * x * B⁻¹ = n * x * n⁻¹` for the plane's normal `n` | `reflection-3d.rst` | `biv_sandwich_eq_normal_sandwich`, 𝒢₃ (`Reflect.lean`) |
| Equally far from both ends ⟺ on the perpendicular bisector | `product-from-projection.rst` | `equidistant_iff_perp_bisector`, 𝒢₂ (`GeometryObjects2D.lean`) |

`cos_between` and `sin_between` are *defined* as fractions of the dot and the wedge, so
before this nothing in Lean said that they were the right triangle's ratios. These
theorems do not start
`tasks/archive/2026/12/19/lean-prove-dot-and-wedge-angle-formulas-any-dimension.md`,
which gives the angle its own meaning in any dimension.

`orthogonal.rst` also cites `cos_perp_iff_mul_eq_wedge`, which existed uncited. The
symbolic Python twins are `tests/test_right_triangle.py` and the checks the `orthogonal`
and `reflection` notebooks already had, now tagged `twin:`.

## Statements re-proved by their page's argument

- `reflectVec_eq_sandwich`: the part along `d` commutes, the part across anticommutes.
- `normSq_reflectVec`: Pythagoras with one leg flipped.
- `dual_wedge_perp_left_dot`/`_right_dot`: regroup `a * ((a ∧ b) * I⁻¹)`; the
  `cross_perp_*_dot` pair cites them.
- `dot_is_sym_part`, `wedge_is_antisym_part`: split both products.
- `I_sq`, `I_sq_eq_sign`, `G2.e_12_sq`: swap neighbours, count the flips.
- `wedge_sides_eq_surveyor`, `wedge_parallel_smul`, `cross_anticomm`: the wedge
  distributes, `a ∧ a = 0`, and a swap flips the sign.
- `Bootstrap2D`'s `mul_proj_eq_dot`, `mul_reject_eq_wedge`, `proj_eq_dot_mul_inverse`.
- `rot_add_vec`, `rot_smul`, `rot_basis_decomp`: rotating is multiplying by the
  full-angle rotor.
- `project_add_reject`: `(a * B) * B⁻¹ = a`, with `a * B` split into two parts.
- `dot_cross_eq_signedVolume`: move `I⁻¹` outside the product.

No theorem had to fall back to its coordinate proof. Small supporting steps
(`mul_wedge_self`, `mul_biv_eq_inner_add_wedge`, `dual_s`, `wedge_assoc`, the sign laws)
are coordinate leaves or close to it.

**Two signatures changed**, though the plan was to keep them all. `G3`'s
`dual_wedge_perp_right_dot` and its cosine form `dual_wedge_perp_right` now also ask
that `a` is a vector, which the argument needs. `G2.proj_eq_dot_mul_inverse` lost two
hypotheses it never needed, and now matches 𝒢₃'s.

## Removed

`G3.signedVolume_eq_rVectorPart_three` and `G2.signedArea_eq_rVectorPart_two`, which
said that the coefficient read off is the coefficient read off. The 2026-11-22 review
had reached the same verdict (`tasks/review/2026/11/22/lean-proofs-fit-review.md` §2.4).
`dot_cross_eq_signedVolume`, `signedVolume_eq_det` and `signedArea_eq` still cover the
two methods.

**Considered and kept**, so nobody prunes them on this task's authority:
`Contractions.lean`, `GradeProjection.lean`, `GeneralInverse.lean`, `Exp.lean`,
`G1.lean`, `MathlibBridge.lean`, `area_sq_vec` and `volume_sq_vec` (API coverage or the
oracle); `StudentTrigForms.lean` (the maintainer's decision of 2026-11-22);
`dot_comm_of_inner`, whose doc comment now says it repeats `dot_comm` on purpose; and
`cross_perp_left`/`_right` beside `dual_wedge_perp_left`/`_right`, one fact under the
two names the book and the API use.

The inventory, the coverage map and the note on the removed bridges are in
`tasks/reference/lean-ga-proof-architecture.md`.
