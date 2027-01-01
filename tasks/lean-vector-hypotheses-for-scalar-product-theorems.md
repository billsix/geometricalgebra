# Lean: vector hypotheses for the theorems about vectors that had none

**Done:** 2027-01-01, on branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (go-ahead: William Emerison
Six <billsix@gmail.com>, 2027-01-01)

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5

## What was done

The investigation found 21 theorems stated with `scalarProduct` that are about vectors
on their pages and carried no `IsVector` hypothesis on an operand, so they could not be
restated with `dot`. The maintainer's decision: a theorem gains the hypotheses where
every caller already has vectors; one that a caller uses on a non-vector stays. Each was
read with its callers and decided.

**Fifteen gained a hypothesis for each vector and were restated with `dot`,** in the
same commit (a hypothesis the proof does not use until the statement changes is added
with the restatement, never before). Every caller already had vectors.

| Theorem | Now |
| -- | -- |
| `G2.rotPlane_preserves_dot`, `G3.rotXY_preserves_dot`, `G3.rotXZ_preserves_dot` (were `_preserves_scalarProduct`) | `(dot (R u) (R v)).s = (dot u v).s`, for vectors `u` and `v` |
| `G2.coord1_of_perp`, `G2.coord2_of_perp`, `G3.coord1_of_perp`, `G3.coord2_of_perp`, `G3.coord3_of_perp` | vectors `m` and the frame's; `dot m a2 = zero`, `dot m a1 ≠ zero`, `(dot m x).s / (dot m a1).s = x1` |
| `G2.peelLast_eq_coordinate`, `G2.peelFirst_eq_coordinate`, `G3.peelLast_eq_coordinate`, `G3.peelMid_eq_coordinate`, `G3.peelFirst_eq_coordinate` | a vector `y`; the right side with `(dot …).s` |
| `G2.dot_eq_zero_of_cos_between`, `G3.dot_eq_zero_of_cos_between` (were `scalarProduct_eq_zero_of_cos_between`) | vectors `a` and `b`, now implicit; concludes `dot a b = zero` |

`isVector_rotPlane`, `isVector_rotXY` and `isVector_rotXZ` moved above the theorems
whose statements need them.

**Four stay in the scalar product form:** `G2.sandwich_preserves_scalarProduct`,
`G3.sandwich_preserves_scalarProduct`, `G2.rotorSandwich_preserves_scalarProduct` and
`G3.rotorSandwich_preserves_scalarProduct`. They hold for any two multivectors, and
`sandwich_preserves_cos` uses them on multivectors; a vector hypothesis would weaken
them. They are theorems about the scalar product.

**Two wait:** `Gn.scalarProduct_eq_magnitude_mul_cos` and
`Gn.scalarProduct_eq_zero_of_mem_span`, with the other `Gn` theorems about two vectors,
on the form of "the number read out of the dot product" in `Gn`. They are listed in
`tasks/lean-restate-vector-theorems-with-dot.md`.

## Commit

`9f35eff3`, "proofs: fifteen theorems about vectors gain their vector hypotheses and say
dot". Checks at that commit: `make shell-exec CMD="bash proofs/check.sh"` printed
`[lean] OK` (1700 declarations) and exited 0; `python tools/check_one_step_proofs.py`
read 68 chains and found no fault; `python tools/check_lean_arch_doc_names.py` and
`python tools/check_proof_graph.py` exited 0.

The rule is in `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product
in a statement about two vectors".
