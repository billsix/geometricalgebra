# Lean coverage of `frame.py` — linear independence, Gram–Schmidt, the Hestenes closed form

**Status:** open — unparked together with
`tasks/lean-frame-class-invertible-function.md` (William Emerison Six
<billsix@gmail.com>, 2026-12-10)

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-10-04 (William Emerison Six <billsix@gmail.com>), spun out of
`tasks/archive/2026/10/04/lean-coverage-extend-transforms-frame-gn.md`. **Owner:**
William Emerison Six <billsix@gmail.com>.

**See also:** `tasks/review/2026/10/04/lean-proof-corpus-review.md` §3,
`tasks/archive/2026/11/18/define-frame.md` (the Python-side frame work),
`tasks/reference/lean-ga-proof-architecture.md`,
`tasks/lean-frame-class-invertible-function.md` (the Lean side of the 2026-11-04 `Frame`
class; its theorem 1 overlaps this task's rejection-orthogonality).

## BLUF

Most of `src/gacalc/frame.py` has no Lean coverage:
`are_linearly_independent`/`is_frame` (`a₁∧…∧a_k ≠ 0`), `make_orthogonal_frame_hestenes`
(`c_k = Ã_{k−1} A_k`), and its equivalence with rejection Gram–Schmidt
(`c_k = |A_{k−1}|²·w_k`; tested in `tests/test_frame.py` as parallelism, with an exact
inverse-based sibling, since 2026-10-29). The reciprocal frame and the rejection steps
are covered since 2026-11-07 (`ReciprocalFrame2D/3D.lean`: each rejection is
perpendicular to what it was rejected from, which is most of the rejection Gram–Schmidt
orthogonality). "Done" = a `Frame.lean` (𝒢₃, k ≤ 3; k = 2 also in 𝒢₂ if cheap) with:
dependence ⟺ wedge zero (k = 2: the converse of `Predicates3D.wedge_parallel_smul`,
`a ∧ b = 0 ∧ a ≠ 0 ⟹ ∃ k, b = k·a` — this also closes the `is_parallel_to` half-gap; k =
3 as `signedVolume ≠ 0`), Gram–Schmidt pairwise orthogonality (compose
`reject_perp_dot`; the k = 3 step rejects from a bivector via `G3.project_add_reject`),
and the Hestenes-form equality for k = 2, 3; `make lean` green; coverage table rows
added.

**Update (2026-11-08):** the k = 2 dependence converse is done:
`parallel_of_wedge_eq_zero` and `wedge_eq_zero_iff_parallel` in `Predicates3D.lean` and
`Predicates2D.lean`, which also closed the `is_parallel_to` half-gap
(`tasks/archive/2026/11/08/parallel-wedge-claim.md`). A `Frame.lean` k = 2 case can
reuse them.

**Update (2026-12-10), checked against the tree:** more of the BLUF is done than the
lines above say.

- **Gram–Schmidt = the Hestenes plane rejection (k = 3, 𝒢₃): done.**
  `G3.reject_plane_eq_iterated` (`ReciprocalFrame3D.lean`, added 2026-11-23 by
  `tasks/archive/2026/11/23/lean-proofs-fit-cleanup.md`, phase 6) proves
  `reject (a₁∧a₂) a₃ = a₃ − proj_{a₁}(a₃) − proj_{w₂}(a₃)` with `w₂ = reject a₁ a₂`,
  which is what `make_orthogonal_frame` computes.
- **Pairwise orthogonality: all but one pair stated.** `w₂·w₁ = 0` and `w₃·w₁ = 0`
  follow from `G3.reject_line_facts` / `G3.reject_plane_facts` (and `G2.dot_reject_self`
  in 𝒢₂). `w₃·w₂ = 0` follows from `w₃·a₁ = w₃·a₂ = 0` by linearity, since `w₂` is a
  combination of `a₁` and `a₂`, but no theorem states it.
- **Still open:** dependence ⟺ wedge zero for k = 3 (independence as `vol3 ≠ 0` /
  `signedVolume ≠ 0`); the `w₃·w₂ = 0` corollary; the Hestenes closed form
  `c_k = Ã_{k−1} * A_k` (`make_orthogonal_frame_hestenes`) and its scalar `|A_{k−1}|²`
  against rejection, for k = 2, 3 (no Lean theorem mentions it); the coverage table rows
  in `proofs/README.md`.
- **Where it would go:** the 2026-10-04 plan named a new `Frame.lean`. The frame results
  now live in `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean`, so extending those is
  the other option (open question 2).

## Context — how to read this cold

- Lean today: `wedge_self_vec`, `wedge_parallel_smul`, `reject_perp_dot`,
  `project_add_reject` (`G3`, `Projection3D.lean`; it takes a bivector `B`),
  `Cross.signedVolume`/`dot_cross_eq_signedVolume`, and the `ReciprocalFrame2D/3D.lean`
  rejection facts above are the available ingredients. Existential statements exist
  since 2026-11-08 (`parallel_of_wedge_eq_zero`), so its case split on the nonzero
  component of `a` is the model for k = 3.
- `src/gacalc/frame.py` gained since 2026-10-04: the `Frame` class,
  `make_orthogonal_frame_hestenes_inverse` (the closed form with `inverse`, equal to
  rejection exactly) and `reciprocal_frame`. Proving the inverse form equal to rejection
  is the same proof as the closed form with the scalar cancelled.
- Style and build: `CLAUDE.md` "Coordinates only when needed";
  `lean-ga-proof-architecture.md` (recipes, the hypotheses section, build discipline for
  nested runs).

## Open questions

1. k = 2 in both grades, or 𝒢₃ only? (Recommend both; the 𝒢₂ case is a few lines.)
   **Decision (William Emerison Six <billsix@gmail.com>, 2026-12-10): both.**
2. A new `Frame.lean`, or extend `ReciprocalFrame2D.lean` / `ReciprocalFrame3D.lean`?
   (Recommend extending them, 2026-12-10: the rejection facts and
   `reject_plane_eq_iterated` the remaining theorems build on are already there.)
   **Decision (William Emerison Six <billsix@gmail.com>, 2026-12-10): extend them.**
