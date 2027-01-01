# Lean: `Gn.wedge` as a spelling of `Gn.outer`

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 7

**Difficulty:** 3

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5; `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"

**Depends on:** the answer to question 4 of
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, which
carries it from `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`

## BLUF

In `Gn`, `wedge` is defined for two vectors only (`gradePart 2 (a * b)`), while `outer`
is the general operation. In `G1`, `G2` and `G3`, `wedge` already is the general
operation, and `Gn.dot` was made a spelling of `Gn.inner`. Make `Gn.wedge` a spelling of
`Gn.outer`, with the present definition as a theorem for two vectors. Done when the Lean
gate passes with that definition.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "The general algebra `Gn n`
(every dimension)" and "`wedge` is the sum over grades, written out"; the model is how
`Gn.dot` became `Gn.inner` in `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`.

A name should mean in `Gn` what it means in `G2`, `G3`, Python and the book
(`CLAUDE.md`, "What the Lean proofs are for"). The cost is the proofs in `Gn.lean`,
`GnG2G3.lean` and `GnOperations.lean` that unfold `Gn.wedge`: count them first
(`git grep -n -w wedge -- proofs/GacalcProofs/Gn*.lean`), and each rewrites with the new
theorem (`wedge_vec`, say: `wedge a b = gradePart 2 (a * b)` for two vectors), as the
proofs that unfolded `proj` now rewrite with `proj_vec_eq`.

## Plan

One work commit: the definition, the theorem for two vectors, the proofs that unfolded
the old definition, and the rows of the architecture document. Check:
`make shell-exec CMD="bash proofs/check.sh"` prints `[lean] OK` and exits 0, and
`python tools/check_one_step_proofs.py` finds no fault.

## Decisions

1. **`Gn.wedge` becomes a spelling of `Gn.outer`,** as `Gn.dot` is of `Gn.inner`
   (William Emerison Six <billsix@gmail.com>, 2027-01-01, taking the recommendation;
   answer 4 of
   `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`).

## Open questions

None.
