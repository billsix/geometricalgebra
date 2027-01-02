# Lean: projection and rejection follow from swapping orthogonal vectors

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Created:** 2027-01-01

Two adjacent orthogonal vectors in a product may be exchanged for a minus sign. From
that one fact, `Gn`, `G2` and `G3` now prove what `project` and `reject` do to a vector
`a = p + r`, with `p` inside the space of `B` and `r` perpendicular to it:
`project B a = p` and `reject B a = r`. The argument in words is in
`tasks/reference/dot-wedge-projection-rejection.md`; the theorems are listed in
`tasks/reference/lean-ga-proof-architecture.md`.

## Milestones

The check was `bash proofs/check.sh` (`[lean] OK`, exit 0) and
`python tools/check_one_step_proofs.py` (119 chains, no fault), with 9 tests in
`tests/test_orthogonal_products.py`. Milestones 1 to 4 were checked and committed
together: `efc3e2c3`.

1. **The swap:** `swap_adjacent` in the three algebras, and `Gn.vec_anticomm_perp`.
2. **A line, in `G2` and `G3`:** `project_line_add`, `reject_line_add`.
3. **A plane:** in 𝒢₂ every vector is its own projection and the rejection is 0
   (`project_bivector_eq_self`, `reject_bivector_eq_zero`); in 𝒢₃ both parts are there
   (`project_plane_add`, `reject_plane_add`), also for a plane `a∧b` whose vectors are
   not orthogonal (`project_reject_wedge_plane`).
4. **Any number of orthogonal vectors, in `Gn`,** by induction on the list:
   `project_prod_add`, `reject_prod_add`.
5. **One voice:** this record and the references.

## Decisions

- A plane given as `a∧b`, with `a` and `b` not orthogonal, is covered (William Emerison
  Six <billsix@gmail.com>, 2027-01-02). The proof replaces `b` by its part perpendicular
  to `a`, which gives the same plane.
- A book page on the argument is a task of its own (William Emerison Six
  <billsix@gmail.com>, 2027-01-02):
  `tasks/book-page-projection-by-swapping-orthogonal-vectors.md`.

## What was found

Python's `Gn.reject` takes away a vector or a bivector only, so the test of three
orthogonal vectors writes the formula `(a∧B)*B⁻¹` out. The open task
`tasks/generalize-reject-reflect-higher-grade.md` is about that limit.
