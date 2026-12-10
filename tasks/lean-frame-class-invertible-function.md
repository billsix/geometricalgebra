# Lean equivalents of `Frame` and its `InvertibleFunction`

**Status:** open — unparked together with `tasks/lean-frame-coverage.md` (William
Emerison Six <billsix@gmail.com>, 2026-12-10)

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-11-04 (William Emerison Six <billsix@gmail.com>). This is the
follow-up the maintainer asked for once the sympy version worked ("If it works
symbolically in python now, then make a follow up task to make lean equivalent
versions"). The Python side is in `src/gacalc/frame.py` `Frame`, and the design record
is `tasks/archive/2026/11/04/frame-class-orthonormal-invertible-function.md`.

**Moved out (2026-11-07):** theorems 5 and 6 were proved, for n = 2 and 3, by
`tasks/archive/2026/11/07/lean-reciprocal-frame-and-frame-inverses.md`
(`proofs/GacalcProofs/ReciprocalFrame2D.lean`, `ReciprocalFrame3D.lean`). Theorem 1 is
proved in substance there too: each rejection is perpendicular to the vectors it was
rejected from (`G2.dot_reject_self`; `G3.reject_line_facts`, `G3.reject_plane_facts`),
which gives `w₂·w₁ = 0` and `w₃·w₁ = 0` directly. The remaining pair, `w₃·w₂ = 0`,
follows because `w₂` lies in the plane of `a₁, a₂`, but it is not stated as its own
theorem. (Reconciled 2026-11-09, `tasks/review/2026/11/08/repo-review.md` §9.1.)
Theorems 2–4 remain here, on hold, plus that one-line corollary of theorem 1.

**Overlaps:** `tasks/lean-frame-coverage.md` (Lean coverage of the rest of `frame.py`:
linear independence, rejection Gram–Schmidt, and the Hestenes closed form; parked by the
maintainer 2026-10-04). This task needs that one's rejection-orthogonality result, so do
that part first or together. Whether this task un-parks it is the maintainer's call.

## BLUF

Machine-check, in `proofs/GacalcProofs/`, the facts the Python `Frame` relies on and its
tests check symbolically, for 𝒢₂ and 𝒢₃ (`G2`/`G3`), in the house style of CLAUDE.md
"Coordinates only when needed" (vectors in, scalars only in the proof body). Done = the
theorems below build under `make lean` with no `sorry`, each cited from the matching
Python docstring or test.

## Context (read first)

- `tasks/reference/frames-qr-and-reciprocal-frames.md`: the math, and why the frame uses
  the orthogonal set (`w_j`, coefficients `(w_j · v_i) / |w_j|²`) rather than
  orthonormal.
- `tasks/reference/lean-ga-proof-architecture.md` and
  `tasks/reference/lean-for-gacalc.md`: proof architecture, the
  object-in/scalars-in-the-body style, the teaching order of the `G2`/`G3` files.
- `tests/test_frame_class.py`: the symbolic statements to mirror.
- `proofs/GacalcProofs/Projection2D.lean` / `Projection3D.lean` (where `proj` and
  `reject` are defined) and `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean` (the
  frame results so far): the results to reuse.

## Status of theorems 2–4 (checked against the tree, 2026-12-10)

- **Theorem 2 is proved in substance, for n = 2 and 3.** Its entries are the rejection
  facts the 2026-11-07 work stated for the peel: `w₂·v₁ = 0` (`G2.dot_reject_self`,
  `G3.reject_line_facts`), `w₃·v₁ = w₃·v₂ = 0` (`G3.reject_plane_facts`), and
  `w_i·v_i = |w_i|²` (`G2.dot_reject_second`, `G3.reject_line_facts`,
  `G3.reject_plane_facts`; `w₁ = v₁` is trivial). Two gaps: no theorem states the table
  as one fact, and the 3D `w₃` there is the Hestenes plane rejection, tied to `Frame`'s
  iterated rejection by `G3.reject_plane_eq_iterated` (added 2026-11-23).
- **Theorem 4 holds in coordinates only.** `G2.normSq_reject_vec`,
  `G3.normSq_reject_line_vec` and `G3.normSq_reject_plane_vec` give `|w_i|²` as a ratio
  that `normSq_wedge_vec` / `normSq_wedge_vec3` / `normSq_vol3_vec` identify as
  `|A_i|² / |A_{i−1}|²`. The object statement `|w_i|² * |A_{i−1}|² = |A_i|²` is not
  written.
- **Theorem 3 (rebuild) is not proved.** `reconstruct` / `reconstruct_dual` rebuild `y`
  from the reciprocal frame, and `invPeel_comb` inverts the peel. Neither is the
  expansion of `v_i` in the `w_j`.

## Theorems (for 𝒢₂ and 𝒢₃, frame `v_1 … v_n`, `n = 2, 3`, independence as a hypothesis)

1. **Orthogonality:** the rejection orthogonalization gives `w_i · w_j = 0` for `i ≠ j`.
   Shared with `lean-frame-coverage.md`.
2. **Triangular coefficients:** `(w_j · v_i) = 0` for `j > i`, and
   `(w_i · v_i) = |w_i|²`, so the coefficient table is triangular with a unit diagonal.
3. **Rebuild:** `v_i = Σ_j ((w_j · v_i) / |w_j|²) * w_j`, which is what `iter(frame)`
   computes.
4. **Volume:** `|w_i|² * |A_{i-1}|² = |A_i|²` with `A_i = v_1 ∧ … ∧ v_i`, hence
   `Π |w_i|² = |v_1 ∧ … ∧ v_n|²`.
5. **Round trip:** with `f(x) = Σ (x · e_i) * v_i` and `g` the back-substitution
   inverse, `g (f x) = x` and `f (g y) = y` for all vectors `x`, `y`. This is the Lean
   form of the maintainer's `(f⁻¹ ∘ f)(x) == x` requirement.
6. **Last reciprocal:** `(w_n / |w_n|²) · v_j = δ_{nj}`.

## Plan

1. Decide with the maintainer whether `lean-frame-coverage.md` is un-parked first
   (theorem 1 lives there), or theorem 1 is proved here.
2. State the 𝒢₂ versions, then 𝒢₃. In 𝒢₂ the back-substitution is two steps and could be
   stated concretely; in 𝒢₃ keep the same shape.
3. Cite each theorem by name from the Python `Frame` docstring and
   `tests/test_frame_class.py`.
4. Per CLAUDE.md's three-forms rule, the prose + LaTeX book page remains open; the
   notebooks task (`tasks/archive/2026/11/04/frame-notebooks-epix.md`) left it as a
   `TODO prose` comment in `book/docs/frames-qr.rst`, which is its home.

## Open questions

1. *(Mostly moot since 2026-11-07: theorem 1's substance is proved, see the header. Only
   the `w₃·w₂ = 0` corollary is left, which can be stated here.)* Un-park
   `tasks/lean-frame-coverage.md` together with this task, or keep that one parked? **On
   hold (William Emerison Six <billsix@gmail.com>, 2026-11-04): "hold off on that for
   now".** **Decision (William Emerison Six <billsix@gmail.com>, 2026-12-10): unpark
   both and do them together**, on the recommendation; the new theorems go in
   `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean` (`tasks/lean-frame-coverage.md`
   question 2).
