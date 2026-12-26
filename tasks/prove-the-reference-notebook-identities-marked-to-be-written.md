# Prove the reference-notebook identities marked "(proof: to be written)"

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19;
`tasks/archive/2026/11/30/reference-notebooks-lookup-only-drop-the-equality-checks.md`

## BLUF

Six lines in five reference notebooks end "(proof: to be written)". Each form is
asserted by a test, so it is checked and not proved. Done means each line names a Lean
theorem or a teaching page, and no notebook carries the placeholder.

## Context

- Find them: `git grep -n "proof: to be written" -- notebooks`. On 2026-12-26:
  `reference-dot-product.py` (two: a vector dotted with a bivector, in the plane and in
  space), `reference-projection-rejection.py` (the rejection in the plane as one number
  times the quarter turn of `a`), `reference-reciprocal-frame.py` (the first reciprocal
  vector in space as a cross product over the signed volume),
  `reference-scalar-product-contractions.py` (a vector contracted into a bivector is
  their dot product), `reference-wedge-product.py` (the sign of a triple wedge against
  the signed volume).
- The source task listed seven; the quarter-turn one has since been given its proof.
- How a reference page cites a proof: `tasks/reference/demo-and-book-notebooks.md` ("A
  reference page states; it does not demonstrate").
- Some may already be proved under another name: search `proofs/GacalcProofs/` before
  writing a theorem (`ReciprocalFrame3D.lean`, `Cross.lean`, `Measures.lean`).

## Plan

1. For each identity, find an existing theorem or write one; `make lean`.
2. Replace each placeholder with the theorem's name and file; add the `twin:` tag to the
   test in `tests/test_reference_notebook_identities.py`.
3. Re-run the five notebooks.
