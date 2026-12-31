# Lean: the first chains from `Gn` to coordinates (grade part, outer, wedge, dot)

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-31), not started

**Priority:** 6

**Difficulty:** 6

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Findings (2026-12-31)" and its open questions 1 to 5

**Depends on:** `tasks/archive/2026/12/31/lean-chain-shared-links.md`,
`tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`; better after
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

**The maintainer's answers** (the source task's "Decisions"): a step holds one group of
facts; `ring` or `module` may close a chain, with the comment the rule requires; a chain
replaces the proof of the existing theorem; the `_table` theorems become chains; the
batch also holds the inner product and the reverse.

## Plan

1. **The wedge of two vectors, `n = 2`.** Put `gradePart_two_mul_coords` and
   `outer_vec_coords` in `GnG2G3.lean` from the reference document. Re-prove
   `toG2_wedge` as a chain: `outer_vec` (backwards), `toG2_outer`, and nothing else.
   Mark each with `-- chain` on the line above.
2. **The dot of two vectors, `n = 2`**: from `scalarProduct a b = (a * b) ∅` through
   `vector_eq_coords`, the basis products and the coefficient of `1`, to
   `a₁*b₁ + a₂*b₂`; then `toG2_scalarProduct` and `G2.scalarProduct_vec`.
3. **`a*b = a·b + a∧b`, `n = 2`**: `G2.mul_eq_scalarProduct_add_wedge` proved from
   `Gn.mul_eq_scalarProduct_add_wedge` by `ofG2`, `toG2_mul`, `toG2_add`,
   `toG2_scalarProduct`, `toG2_outer` and `toG2_ofG2`. `G2.lean` cannot import
   `Gn.lean`, so the chain is a theorem in `GnG2G3.lean` with the same statement under a
   `Gn`-side name only if the maintainer accepts a second name; otherwise state it as
   `toG2 (a * b) = G2.add (G2.scalar (scalarProduct a b)) (G2.wedge (toG2 a) (toG2 b))`,
   which is a new statement. The agent chose the new statement, as `toG2_mul_of_vectors`
   or a name in that style, and left `G2.mul_eq_scalarProduct_add_wedge` and its proof
   alone; the maintainer may ask for the other.
4. **The inner product and the reverse, `n = 2`**: `toG2_inner` and `toG2_reverse` as
   chains (the reverse from `reverse_eq_sum_gradePart`), and the dot of two vectors
   again from `inner`, ending through `inner_vec`.
5. **The `_table` theorems** (`wedge_table`, `inner_table`, `reverse_table`) in
   `G2.lean`, as chains down to the fields, by the reference document's rule for them.
   They cite nothing from `Gn`, so they stay in `G2.lean`. Measure the first one before
   writing the rest; if a chain for `wedge_table` runs past about 40 steps, split it
   into one sub-chain per term of the sum, each its own theorem.
6. The same for `n = 3`, then `n = 1`.
7. Record, per chain, the steps Lean forced apart and the ones it let pass, in the
   reference document, as the 2026-12-31 table does for the wedge.
8. `make lean`. No `twin:` tag changes unless a theorem's name changes.

**Write each step's comment as the sentence a page would print beside it**: the pages
and notebooks are written from these chains
(`tasks/book-pages-for-chains-from-gn-to-coordinates.md`), and the student reading them
knows coordinates and not the general notation.

## Not in this task

Reverse, `|A|²`, `I²`, Lagrange, the measures (the next group); the results with no
statement in `Gn`; the check tool; book pages.
