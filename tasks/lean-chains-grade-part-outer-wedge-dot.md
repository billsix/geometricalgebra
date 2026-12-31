# Lean: the first chains from `Gn` to coordinates (grade part, outer, wedge, dot)

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-31

**Source:** `tasks/lean-one-step-chain-from-gn-to-coordinates.md`, "Findings
(2026-12-31)" and its open questions 1 to 5

**Depends on:** `tasks/lean-chain-shared-links.md`,
`tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`; better after
`tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`, which removes
the one step of the wedge chain that is not a rewrite

## BLUF

Write the first group of results as chains of one-step proofs from the symbolic `Gn`
statement to the coordinate formula in `G2`, then `G3`, then `G1`: the wedge and the dot
of two vectors, and `a*b = a·b + a∧b`. Each chain follows the rule in
`tasks/reference/lean-one-step-proof-chains.md` and is the proof of the existing theorem
where one exists. Done when the five results below have chains for `n = 2` and `n = 3`,
`make lean` passes, and the reference document's table shows their state.

## Context

Read first: `tasks/reference/lean-one-step-proof-chains.md`, whole. It holds the rule,
the wedge chain for `n = 2` exactly as it compiled on 2026-12-31 (three theorems,
`gradePart_two_mul_coords`, `outer_vec_coords`, `toG2_outer_vec`; the scratch file was
deleted, so copy them from the document), and the table "Which results can have a
chain".

**Waits on the maintainer's answers** to questions 1 to 5 of the source task: what one
step may hold, whether `ring` may close a chain, where chains live, and which results
come first. The plan is for the recommended answers.

## Plan

1. **The wedge of two vectors, `n = 2`.** Put `gradePart_two_mul_coords` and
   `outer_vec_coords` in `GnG2G3.lean` from the reference document. Re-prove
   `toG2_wedge` as a chain: `outer_vec` (backwards), `toG2_outer`, and nothing else.
   Mark each with `-- chain` on the line above.
2. **The dot of two vectors, `n = 2`**: from `dot a b = (a * b) ∅` through
   `vector_eq_coords`, the basis products and the coefficient of `1`, to
   `a₁*b₁ + a₂*b₂`; then `toG2_dot` and `G2.dot_vec`.
3. **`a*b = a·b + a∧b`, `n = 2`**: `G2.mul_eq_dot_add_wedge` proved from
   `Gn.mul_eq_dot_add_wedge` by `ofG2`, `toG2_mul`, `toG2_add`, `toG2_dot`, `toG2_outer`
   and `toG2_ofG2`. `G2.lean` cannot import `Gn.lean`, so the chain is a theorem in
   `GnG2G3.lean` with the same statement under a `Gn`-side name only if the maintainer
   accepts a second name; otherwise state it as
   `toG2 (a * b) = G2.add (G2.scalar (dot a b)) (G2.wedge (toG2 a) (toG2 b))`, which is
   a new statement. Ask before choosing.
4. The same three for `n = 3`, then `n = 1`.
5. Record, per chain, the steps Lean forced apart and the ones it let pass, in the
   reference document, as the 2026-12-31 table does for the wedge.
6. `make lean`. No `twin:` tag changes unless a theorem's name changes.

## Not in this task

Reverse, `|A|²`, `I²`, Lagrange, the measures (the next group); the results with no
statement in `Gn`; the check tool; book pages.
