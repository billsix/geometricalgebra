# Lean: every operation of `G1`, `G2` and `G3` is `Gn`'s, for all multivectors

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 4

**Source:** `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`,
"Findings (2026-12-31)", "The missing bridges"

## What was done

`proofs/GacalcProofs/GnG2G3.lean` carried the product, the reverse, `|A|²` and the
scalar product from `Gn` to `G2` and `G3`, and the wedge for two vectors only. It now
carries everything the three files define for a pair of multivectors:

- **The grade part** (`toG1_gradePart`, `toG2_gradePart`, `toG3_gradePart`).
- **The outer and inner products of any multivectors** (`toG2_outer`, `toG2_inner`, and
  the same for `G1` and `G3`), written as chains: Hestenes' sum over grades, the sum
  written out term by term, for the inner product the terms with a grade 0 dropped, each
  term carried across, and the definition in `G2.lean`. No coordinates appear.
  `toG2_dot` is `toG2_inner`, since `dot` is `inner`.
- **All of `G1`,** which had no bridge: `toG1`, `ofG1`, the blades of 𝒢₁, the product
  and every operation above.
- **A vector carried back to `Gn`** (`isVector_ofG1`, `isVector_ofG2`, `isVector_ofG3`).

`toG2_wedge` and `toG3_wedge` keep their statements, and are now two rewrites:
`outer_vec` backwards, then `toG2_outer`.

The file kept its name, though it now covers `G1` too. The proof gate went from 1497
declarations to 1536, and no existing theorem's statement changed.

The general associativity of `outer`, and `dual` for general `n`, stay in
`tasks/lean-theorems-left-unstated-2026-12-19.md`.

## Milestones

1. The bridges, in all three algebras: `f86a49f8`.
2. This record, and the reference documents in one voice.
