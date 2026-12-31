# Lean: the shared links every chain from `Gn` to coordinates cites

**Status:** proposed — needs go-ahead

**Priority:** 6

**Difficulty:** 4

**Created:** 2026-12-31

**Source:** `tasks/lean-one-step-chain-from-gn-to-coordinates.md`, "Findings
(2026-12-31)"

**Next:** `tasks/lean-chains-grade-part-outer-wedge-dot.md`

## BLUF

A chain of one-step proofs cites the same few facts again and again, and 13 of the ones
the first chain needed do not exist. State and prove them once, in the files the chains
will import, each in a shape a single `rw` can use. Done when the table below is in the
tree and `make lean` passes. No existing proof changes.

## Context

Read first: `tasks/reference/lean-one-step-proof-chains.md`, "The shared links" (which
facts exist, and which exist in a shape only `simp` can use) and "The worked chain";
`proofs/GacalcProofs/Gn.lean` sections 5 and 6; `proofs/GacalcProofs/GnG2G3.lean`.

Each was proved in a scratch file on 2026-12-31 (deleted); the proofs are short and
recorded here.

## Plan

In `Gn.lean`, for every `n`:

| Fact | Proof that built |
| -- | -- |
| `gradePart_add`, `gradePart_smul`, `gradePart_neg` | `ext S; by_cases h : S.card = r <;> simp [gradePart, h]` |
| `gradePart_e_of_card (h : S.card = r) : gradePart r (e S) = e S` | `ext T; by_cases hT : T = S`, then `simp [gradePart, e, …]` in each case |
| `gradePart_e_of_card_ne (h : S.card ≠ r) : gradePart r (e S) = 0` | the same |
| `gradePart_one_of_isVector (ha : IsVector a) : gradePart 1 a = a` | `rw [gradePart_vec ha, ite_eq_left rfl]`; check the lemma name against the pinned Mathlib |
| `gradePart_of_isVector_of_ne (ha : IsVector a) (hr : r ≠ 1) : gradePart r a = 0` | `rw [gradePart_vec ha, ite_eq_right hr]`; the same check |
| `e_empty : (e ∅ : Gn n) = 1` | `rfl` |
| `reverse_add` | as `reverse_sub` |

In `GnG2G3.lean` (or one file per dimension, if the maintainer prefers), for `n = 2`,
then `n = 3`, then `n = 1`:

| Fact | Proof that built (`n = 2`) |
| -- | -- |
| `sum_range_three` (and two, four terms) | `simp [Finset.sum_range_succ]` |
| the products of the basis vectors: `e {0} * e {0} = 1`, `e {0} * e {1} = e {0, 1}`, `e {1} * e {0} = -e {0, 1}`, `e {1} * e {1} = 1` | `rw [e_mul_e, show sign … = … from by decide, show … ∆ … = … from by decide]`, then `norm_num` |
| `vector_eq_coords (ha : IsVector a) : a = a {0} • e {0} + a {1} • e {1}` | `ext S`, the four cases of `univ_blade2`, `simp (decide := true) [e, ha …]` |
| `toG2` of each basis blade (`toG2 (e {0, 1}) = G2.e_12`, …) | `ext <;> simp (decide := true) [toG2, e, G2.e_12]` |
| `toG2 (vec x) = G2.vec (x 0) (x 1)` | not built |

Name the `n = 2` basis products so that they do not collide with `G2.e_1_mul_e_2` and
its neighbors: they live in namespace `Gn`.

`make lean`, then add the new names to `tasks/reference/lean-one-step-proof-chains.md`
("exists today: yes") and to the inventory of
`tasks/reference/lean-ga-proof-architecture.md`.

## Not in this task

Any chain; any change to an existing proof; `toG2_gradePart`, `toG2_outer` and
`toG2_inner`, which are in `tasks/lean-bridges-from-gn-for-all-grades-and-g1.md`.
