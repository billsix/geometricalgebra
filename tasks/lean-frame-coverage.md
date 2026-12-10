# Lean coverage of `frame.py` — linear independence, Gram–Schmidt, the Hestenes closed form

**Created:** 2026-10-04 (William Emerison Six <billsix@gmail.com>), spun out of
`tasks/archive/2026/10/04/lean-coverage-extend-transforms-frame-gn.md`; parked the same
day ("I'm not ready for frames yet"). **Closed:** 2026-12-10, done together with
`tasks/archive/2026/12/10/lean-frame-class-invertible-function.md`.

**See also:** `tasks/review/2026/10/04/lean-proof-corpus-review.md` §3,
`tasks/archive/2026/11/18/define-frame.md` (the Python-side frame work),
`tasks/reference/lean-ga-proof-architecture.md` (inventory and coverage map).

## Outcome

`src/gacalc/frame.py` is machine-checked for n = 2 and 3, in
`proofs/GacalcProofs/ReciprocalFrame2D.lean` and `ReciprocalFrame3D.lean`:

- **Independence ⟺ the wedge is nonzero.** Two vectors: `wedge_eq_zero_iff_parallel`
  (`Predicates2D.lean`, `Predicates3D.lean`, done 2026-11-08 by
  `tasks/archive/2026/11/08/parallel-wedge-claim.md`). Three vectors in 𝒢₃, for a
  nondegenerate plane `a₁ ∧ a₂`: `vol3_eq_zero_iff_inPlane`
  (`a₁ ∧ a₂ ∧ a₃ = 0 ⟺ ∃ x y, a₃ = x*a₁ + y*a₂`), from `inPlane_of_vol3_eq_zero` and
  `vol3_eq_zero_of_inPlane`.
- **Rejection Gram–Schmidt is pairwise orthogonal.** `G2.dot_reject_self`;
  `G3.reject_line_facts`, `G3.reject_plane_facts` (both 2026-11-07) and
  `G3.dot_reject_plane_reject_line` (`w₃·w₂ = 0`, new). Rejecting `a₃` from `w₁` and
  `w₂` in turn equals rejecting it from the plane: `G3.reject_plane_eq_iterated`
  (2026-11-23, `tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`, phase 6).
- **The Hestenes closed form** `c_k = Ã_{k−1}*A_k = |A_{k−1}|²*w_k`: `hestenes_second`
  (𝒢₂ and 𝒢₃) and `G3.hestenes_third`; with `inverse` for the reverse it equals `w_k`
  exactly: `hestenes_inverse_second`, `G3.hestenes_inverse_third`.
- Coverage rows in `proofs/README.md` and the architecture doc's coverage map;
  `frame.py`'s docstrings cite the theorems; the tests that assert each statement carry
  `twin:` tags, and `tests/test_frame.py`
  `test_vector_in_the_plane_has_zero_volume_symbolic` is the new twin of the
  three-vector dependence.

## Decisions

All William Emerison Six <billsix@gmail.com>, 2026-12-10, each on the agent's
recommendation:

- Unparked together with the `Frame` theorems task.
- The two-vector cases in both algebras, not 𝒢₃ only.
- The theorems extend `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean` instead of a
  new `Frame.lean`, since the rejection facts and `reject_plane_eq_iterated` they build
  on were already there.
- The three-vector dependence is stated as "`a₃` is in the plane of `a₁, a₂`" under a
  nondegenerate-plane hypothesis, the shape of the two-vector
  `parallel_of_wedge_eq_zero` (which assumes `a ≠ 0`), rather than as a nontrivial
  vanishing combination of all three.

## How it was proved

Coordinates only in the proof bodies, as everywhere in these files. The dependence
converse names the plane projection's coordinates as its witnesses,
`x = ((a₁·a₃)*|a₂|² − (a₂·a₃)*(a₁·a₂))/|a₁ ∧ a₂|²` and the symmetric `y`; each component
then closes by `linear_combination` with `(a₁ × a₂)_i` times the zero signed volume,
since what is left over is the rejection `det/|a₁×a₂|² * (a₁ × a₂)`. The closed forms
are `ext` + `field_simp` + `ring` on the `reject_*_vec` leaves.

## Verification

`proofs/check.sh` (the `make lean` gate) passed: `lake build --wfail`, no `sorry`, the
axioms gate on 1143 declarations (`propext`, `Classical.choice`, `Quot.sound` only).
`make format` passed; the frame tests outside the slow marker passed (93), the new test
included.
