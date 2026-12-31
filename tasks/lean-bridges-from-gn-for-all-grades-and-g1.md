# Lean: the missing bridges from `Gn` (grade part, outer, inner, all of `G1`)

**Status:** approved (William Emerison Six <billsix@gmail.com>, 2026-12-31), not started

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`,
"Findings (2026-12-31)", "The missing bridges"

**Depends on:** `tasks/archive/2026/12/31/lean-wedge-as-the-unrolled-sum-over-grades.md`
(for the short proofs), `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md` (for
`toG2_inner`, `toG3_inner`)

**Its prerequisite is met:** done 2026-12-31 on branch `lean-wedge-as-the-unrolled-sum`:
`wedge` is the unrolled sum with every term, and `rVectorPart` is in `G1.lean`,
`G2.lean` and `G3.lean`.

## BLUF

`proofs/GacalcProofs/GnG2G3.lean` carries the product, the reverse, `|A|²` and the dot
from `Gn` to `G2` and `G3`, and the wedge for two vectors only. State the rest: the
grade part, the outer and inner products for all multivectors, and every bridge for
`G1`, which has none. Done when each theorem in the table below is in the tree and
`make lean` passes.

## Context

Read first: `proofs/GacalcProofs/GnG2G3.lean`;
`tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
against `Gn`", its bridges table; `tasks/lean-theorems-left-unstated-2026-12-19.md` (it
lists "the general `outer` is bridged to `G3.wedge` for vectors only" and "a bridge to
`G1`"; this task takes those two items, and leaves it the associativity of `outer` and
`dual` for general `n`).

Built in a scratch file on 2026-12-31 and deleted: `toG2_gradePart`
(`rcases r with _ | _ | _ | r <;> ext <;> simp […]` with the four `card` facts),
`toG2_outer` and `toG2_inner`. With `wedge` defined as the nine-term sum the proof of
`toG2_outer` was: `show` the definition of `outer` at `n = 2`; write both sums out;
`simp only [toG2_add, toG2_gradePart, toG2_mul]`; `rfl`. 279 heartbeats.

**Names since `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md` (its six
milestones were committed on 2026-12-31):** what was `dot` is `scalarProduct`, so the
bridge is `toG2_scalarProduct` and the `G1` one `toG1_scalarProduct`; `dot` is `inner`,
so `toG2_dot` follows from `toG2_inner`. `reverse` is unrolled, so `toG1_reverse` is
proved against that form.

## Plan

| Theorem | Statement |
| -- | -- |
| `toG2_gradePart`, `toG3_gradePart` | `toG2 (gradePart r A) = G2.rVectorPart r (toG2 A)` |
| `toG2_outer`, `toG3_outer` | `toG2 (outer A B) = G2.wedge (toG2 A) (toG2 B)`, no `IsVector` |
| `toG2_inner`, `toG3_inner` | `toG2 (inner A B) = G2.inner (toG2 A) (toG2 B)` |
| `isVector_ofG2`, `isVector_ofG3` | the converse of `isVector_toG2` |
| `univ_blade1`, `sum_blade1`, `toG1`, `ofG1`, `toG1_ofG1`, `ofG1_toG1` | as for `n = 2` |
| `toG1_mul`, `_add`, `_sub`, `_neg`, `_smul`, `_one`, `_reverse`, `_normSq`, `_magnitude`, `_dot`, `_gradePart`, `_outer` | as for `n = 2` |

1. `GnG2G3.lean` imports `Trig` and `GnAngle` today; it will also need `G1` and, for
   `rVectorPart`, nothing new once the wedge task has moved it. Rename the file only if
   the maintainer asks; its header and the architecture document name it.
2. Keep `toG2_wedge`/`toG3_wedge` (two vectors); after `toG2_outer` each is `outer_vec`
   and `toG2_outer` in two rewrites.
3. `make lean`; then the "Bridges" and "Not proved" paragraphs and the inventory table
   of `tasks/reference/lean-ga-proof-architecture.md`, and the two items in
   `tasks/lean-theorems-left-unstated-2026-12-19.md`.
