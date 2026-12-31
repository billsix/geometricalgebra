# Python twins for the Lean theorems about the unrolled definitions

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 9

## What was done

`tests/test_lean_twins.py` computes, with symbolic coefficients, the identities that the
Lean of 2026-12-31 proves, and each test and its Lean theorem carry the same `twin:`
comment (`tasks/reference/lean-python-notebook-workflow.md`):

- **In 𝒢₁, 𝒢₂ and 𝒢₃,** one test run in each: `mul_table`, `eq_sum_rVectorPart`,
  `mul_eq_sum_rVectorPart_mul`, `wedge_table`, `inner_table`, `reverse_table` and
  `inner_vec`. A test writes the general formula as a sum over grades, or over pairs of
  basis blades for the product, and compares it with gacalc's operation.
- **In 𝒢₃:** `inner_vb_eq_inner`; and `project_vec`, `project_add_reject`, `reflect_vec`
  and `dual_outer_coords` of `GnOperations.lean`. The twin of `Gn.sandwich_vec` was
  already there, under `G3.reflectVec_eq_sandwich`.

The chains that only carry a result between `Gn` and `G2` or `G3` have no twin: Python
has one definition of each operation, so there is nothing to compare. The distributive
laws have none either: `notebooks/displayproofs.py` shows and checks them.

Every test runs in under a second, so none is marked `slow`. The page and notebook, the
third form, are `tasks/book-geometric-product-by-grades-then-distribution.md` and
`tasks/book-pages-for-chains-from-gn-to-coordinates.md`.
