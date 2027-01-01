# Lean: `Gn.wedge` is a spelling of `Gn.outer`

**Done:** 2027-01-01, on branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (decision: William Emerison
Six <billsix@gmail.com>, 2027-01-01, answer 4 of
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, a
question carried from `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`)

## What was done

In `Gn`, `wedge a b` was `gradePart 2 (a * b)`, a definition for two vectors only, while
`outer` was the general operation. In `G1`, `G2` and `G3`, `wedge` already was the
general operation, and `Gn.dot` was a spelling of `Gn.inner`. Now
`Gn.wedge A B := outer A B`, so the name means in `Gn` what it means everywhere else.

- **The former definition is `wedge_vec`:** `wedge a b = gradePart 2 (a * b)` for two
  vectors. It is `outer_vec`, which now states that form of the outer product (it used
  to say `outer a b = wedge a b`, which is the definition now).
- `gradePart_vec`, `gradePart_one_of_isVector`, `gradePart_of_isVector_of_ne` and
  `outer_vec` moved up in `Gn.lean`, to directly below `wedge`: the proofs about the
  wedge of two vectors start with `wedge_vec`, and it needs them.
- Five proofs of `Gn.lean` that unfolded `wedge` rewrite with `wedge_vec` first
  (`mul_eq_scalarProduct_add_wedge`, `wedge_antisymm`, `lagrange`, `wedge_self`).
  `wedge_add_right` and `wedge_smul_right` have no hypotheses, so they are proved from
  `outer` (the grade part and the product are linear) and hold for all multivectors, as
  they did.
- `toG2_wedge` and `toG3_wedge` lost their `IsVector` hypotheses: each is `toG2_outer`
  or `toG3_outer` under the other name.
- Two chains of `GnOperations.lean` (`project_add_reject`, `mul_eq_inner_sub_outer`)
  gained a step, "the outer product is the wedge", by `rfl`: the chain checker allows
  one justification for each step.

No theorem of `G1`, `G2` or `G3`, no Python twin and no book page changed.

## The commits

One work commit and the documents, a task with a plan and no milestones:

- The work: `6b8c7b1e`. Check: `make shell-exec CMD="bash proofs/check.sh"` printed
  `[lean] OK` and exited 0 (1690 declarations pass the axioms gate), and
  `python tools/check_one_step_proofs.py` read 68 chains and found no fault.
- The documents (`tasks/reference/lean-ga-proof-architecture.md`,
  `tasks/reference/lean-one-step-proof-chains.md`): `edca4560`.
- This done-record: VOICE_COMMIT.
