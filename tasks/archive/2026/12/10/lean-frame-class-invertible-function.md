# Lean equivalents of `Frame` and its `InvertibleFunction`

**Created:** 2026-11-04 (William Emerison Six <billsix@gmail.com>), the follow-up the
maintainer asked for once the sympy version worked ("If it works symbolically in python
now, then make a follow up task to make lean equivalent versions"); put on hold the same
day ("hold off on that for now"). **Closed:** 2026-12-10, done together with
`tasks/archive/2026/12/10/lean-frame-coverage.md`. The Python side is
`src/gacalc/frame.py` `Frame`; its design record is
`tasks/archive/2026/11/04/frame-class-orthonormal-invertible-function.md`.

## Outcome

Every theorem on the list holds for n = 2 and 3, in
`proofs/GacalcProofs/ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean`, frame
`v₁ … vₙ`, orthogonal set `w₁ = v₁, w₂, w₃`, independence as a hypothesis:

1. **Orthogonality, `w_i·w_j = 0`:** `G2.dot_reject_self`; `G3.reject_line_facts`,
   `G3.reject_plane_facts` (2026-11-07), and `G3.dot_reject_plane_reject_line`
   (`w₃·w₂ = 0`, 2026-12-10).
2. **Triangular coefficients with a unit diagonal:** `frame_coefficients_triangular`
   (2026-12-10), one statement bundling the rejection facts above. Its 3D `w₃` is the
   plane rejection, which `G3.reject_plane_eq_iterated` (2026-11-23) ties to `Frame`'s
   iterated one.
3. **Rebuild, `v_i = Σ_j ((w_j·v_i)/|w_j|²)*w_j`:** `rebuild_second` (both algebras) and
   `G3.rebuild_third` (2026-12-10), stated over `j ≤ i`; the terms with `j > i` vanish
   by theorem 2. `v₁ = w₁` needs no theorem.
4. **Volume, `|w_i|²*|A_{i−1}|² = |A_i|²`:** `G2.normSq_reject_mul`,
   `G3.normSq_reject_line_mul`, `G3.normSq_reject_plane_mul`, and the product
   `G3.prod_normSq_orthogonal` (2026-12-10).
5. **Round trip** and 6. **last reciprocal:** proved 2026-11-07 by
   `tasks/archive/2026/11/07/lean-reciprocal-frame-and-frame-inverses.md`
   (`invReciprocal_frameMap`, `frameMap_invReciprocal`, `invPeel_frameMap`,
   `frameMap_invPeel`, `invReciprocal_eq_invPeel`; `recip2_eq_reject_div`,
   `recip3_eq_reject_div`).

`Frame.coefficients()`, `make_orthogonal_frame` and the two Hestenes functions cite the
theorems in their docstrings. The tests in `tests/test_frame_class.py` that assert
theorems 1–4 carry `twin:` tags.

## Decisions

All William Emerison Six <billsix@gmail.com>, 2026-12-10, on the agent's recommendation:
unparked and done together with `tasks/archive/2026/12/10/lean-frame-coverage.md`, in
the existing `ReciprocalFrame2D/3D.lean` rather than a new file.

## How it was proved

Theorems 1, 3 (for `v₂`) and 4 compute on the `reject_*_vec` coordinate leaves. Theorem
3 for `v₃` is structural: it rewrites `w₃` with `reject_plane_eq_iterated`, sets the
last coefficient to `1` by `w₃·v₃ = |w₃|²`, and the rest is `ring` on the components. In
𝒢₂, `field_simp` could not clear the squared area from the `w₂` coefficient, so that
proof first replaces `(w₂·v₂)/|w₂|²` by `1` (`dot_reject_second`, `div_self`).

## Left open

The three-forms rule's prose + LaTeX page for frames is still the `TODO prose` comment
in `book/docs/frames-qr.rst` (left there by
`tasks/archive/2026/11/04/frame-notebooks-epix.md`), to be written in the maintainer's
voice. This task did not write it.

## Verification

As recorded in `tasks/archive/2026/12/10/lean-frame-coverage.md`: `proofs/check.sh`
passed on 1143 declarations, `make format` passed, and the frame tests passed.
