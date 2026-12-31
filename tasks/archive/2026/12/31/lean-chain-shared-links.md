# Lean: the shared links every chain from `Gn` to coordinates cites

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 3

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Findings (2026-12-31)"

## What was done

The facts that every chain of one-step proofs cites were stated once, each in a shape a
single `rw` can use. The table of them, with where each lives, is in
`tasks/reference/lean-one-step-proof-chains.md`, "The shared links". Three are results a
student needs to see, and are written as marked chains:

- **A multivector is the sum of its grade parts** (H&S eq. 1.9), as `A = (the sum)`, the
  way a chain starts. `eq_sum_rVectorPart` stands directly below `rVectorPart` in
  `G1.lean`, `G2.lean` and `G3.lean`, and runs down to the coefficients; `Gn` has
  `eq_sum_gradePart`. They replaced `Gn.sum_gradePart` and the two
  `rVectorPart_complete`, which stated the equation the other way round and which
  nothing cited.
- **The product, expanded by grades,** `A*B = Σ_r Σ_s ⟨A⟩_r*⟨B⟩_s`:
  `Gn.mul_eq_sum_gradePart_mul`, and `mul_eq_sum_rVectorPart_mul` with 4, 9 and 16 terms
  in the grouping `wedge` uses. The decomposition and distributivity are separate steps
  with separate comments, as the maintainer asked.

**The reverse by grades** went through for every `n` (`Gn.reverse_eq_sum_gradePart`),
since `Gn.sign_self` already gave the sign of a blade; no fallback to `n = 2` and
`n = 3` was needed.

The agent's own choices, for the maintainer to overrule:

- **The facts for one `n` with colliding names are in namespaces `Gn.Dim2` and
  `Gn.Dim3`,** each with its own notation for the basis blades (`e₁`, `e₁₂`).
- **`n = 1` waited for `toG1`,** which
  `tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md` adds.
- **`Gn.eq_sum_gradePart` is not marked as a chain:** it is one fact about finite sums,
  proved coefficient by coefficient.

The proof gate went from 1442 declarations to 1497. No other theorem's statement
changed.

## Milestones

1. The facts, in all four algebras: `03f21d73`.
2. This record, and the reference documents in one voice.
