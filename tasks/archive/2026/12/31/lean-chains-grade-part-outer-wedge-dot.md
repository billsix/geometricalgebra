# Lean: the first chains from Hestenes' definitions to coordinates

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 5

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Findings (2026-12-31)" and its open questions 1 to 5

## What was done

The first group of results was written as chains of one-step proofs, by the rule in
`tasks/reference/lean-one-step-proof-chains.md`, whose section "The chains in the tree"
lists them:

- **Two vectors, from the definition to coordinates,** for `n = 2` and `n = 3`, and for
  `n = 1` where the result exists: the outer product, the scalar product and the inner
  product.
- **`a*b = a·b + a∧b`** carried across to `G2` and `G3`, and **the reverse** to all
  three algebras.
- **`wedge_table`, `inner_table` and `reverse_table`** as chains down to the fields, in
  all three algebras.

The agent's own choices, for the maintainer to overrule:

- **One shared result, `mul_coords`,** the product of two vectors in coordinates. The
  plan had the distributing steps inside the wedge's chain and again inside the scalar
  product's; now a student multiplies out once and reads both off the result.
- **A leaf for each product of two grade parts** (`mul_grades_1_2` and the like).
  Without them the second step of `G3.wedge_table` would write out 1024 products, most
  of them 0.
- **`mul_table` stayed a leaf,** for the same reason.
- **`a*b = a·b + a∧b` across the bridge is a new statement** (`toG2_mul_of_vectors`),
  and `G2.mul_eq_scalarProduct_add_wedge` kept its coordinate proof.

Lean forced nothing apart that the plan had together. It let one thing pass: the
exponents `0*(0−1)/2` and `1*(1−1)/2` are both 0, so one sign fact serves grades 0 and 1
of the reverse, and the step's comment says so.

The proof gate went from 1536 declarations to 1592, and no existing theorem's statement
changed.

## Milestones

1. The chains, in all three algebras: `3240e95d`.
2. This record, and the reference document in one voice.
