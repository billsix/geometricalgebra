# Decide whether Python adopts the general multivector inverse

**Status:** proposed — needs go-ahead

**Priority:** 8

**Difficulty:** 4

**Created:** 2026-12-26

**Source:** `tasks/review/2026/12/26/repo-review.md` §9.2 F19; `CLAUDE.md`, "Assessment
/ known issues", item 2

## BLUF

`inverse` is correct for a blade or versor and raises on a mixed-grade value. The
general closed form for the plane and space is proved in Lean and not implemented in
Python. Done means the maintainer's decision, and if yes the implementation with tests.

## Context

- The proof: `proofs/GacalcProofs/GeneralInverse.lean` (Hitzer and Sangwine's form,
  through the grade involution and the Clifford conjugate).
- Today's code: `inverse` in `src/gacalc/base.py`, and the generated classes' closed
  forms from `tools/gen_specialized.py`.
- Three reference docs say the Python side is open "as its own task" with no task until
  this one: `tasks/reference/lean-for-gacalc.md`, `lean-ga-proof-architecture.md`,
  `proofs/README.md`.
- The library follows Hestenes and Sobczyk, who define the inverse for blades and
  versors; a general inverse is an addition to that, not a correction.

## Open questions

1. Should `inverse` accept a general element of the plane's and space's algebras (the
   Lean form), stay as it is (the agent's recommendation until a notebook or page needs
   it), or gain a separately named method?
