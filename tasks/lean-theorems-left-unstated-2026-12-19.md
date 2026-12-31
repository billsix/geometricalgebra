# Lean: the theorems the 2026-12-19 work left unstated

**Status:** proposed — needs go-ahead

**Priority:** 7

**Difficulty:** 5

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19;
`tasks/archive/2026/12/19/lean-general-gn-product-and-hestenes-dot-wedge.md`, "Not done"

## BLUF

The general-`Gn` Lean work ended with a list of results it did not state. No task has
tracked them since. Done means each is proved, or declined with a reason recorded in
`tasks/reference/lean-ga-proof-architecture.md`.

## Context

The list, from the source task:

- the general `outer` has no associativity theorem;
- `bases(n)` has no theorem;
- "the angle is 0 or π exactly when the vectors are parallel" and "π/2 exactly when
  `a · b = 0`" are not stated, and the triangle angle is not tied to the turning angle
  `|β − α|` of `proofs/GacalcProofs/Rotation2D.lean`'s `uvec`.

Three items of the source list were done on 2026-12-31 and are not above: the bridge
from `outer` to `G1.wedge`, `G2.wedge` and `G3.wedge` for all multivectors, the bridge
to `G1` (`tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`), and
`dual` for general `n`
(`tasks/archive/2026/12/31/lean-gn-definitions-for-dual-inverse-projection.md`).

Read first: `tasks/reference/lean-for-gacalc.md`, `lean-ga-proof-architecture.md`, and
the four-part test for keeping a theorem in
`tasks/archive/2026/12/17/lean-proofs-that-teach-the-book.md`: a theorem earns its place
by what the book, the tests or the graph need. Apply that test to each item before
proving it.

## Plan

1. Apply the test to each item; record the ones declined.
2. Prove the rest in the house style (objects in, scalars only in the body).
3. `make lean`; add `twin:` tags and Python twins where a test exists.
