# Lean: `mul` in `G1`, `G2` and `G3` as the sum over basis blades, and distributivity shown

**Done:** 2026-12-31, on branch `lean-chains-from-gn-to-coordinates` (approved by
William Emerison Six <billsix@gmail.com>, 2026-12-31)

**Part of:** `tasks/archive/2026/12/31/lean-chains-from-gn-to-coordinates.md`, step 2

## What was done

`mul`, the geometric product, was the last definition in `G1`, `G2` and `G3` written as
a finished coefficient table. It became the sum a student gets by writing both factors
in the basis and distributing: 4, 16 and 64 terms, each with the basis product it uses
beside it. `mul_table` proves that the sum is the old table. The laws of the product
(distributivity over `+` and `−`, the scalar and sign laws, associativity) now name the
law of the real numbers they rest on. The proof gate went from 1439 declarations to
1442, the three `mul_table` theorems, and no existing theorem's statement changed
(compared as text between the commits).

How `mul`, `mul_table` and the laws are written, and the rules that follow for a new
proof, are in `tasks/reference/lean-ga-proof-architecture.md`, "`mul` is the sum over
pairs of basis blades".

## Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-31)

1. **The proofs of the distributive laws were rewritten coordinate by coordinate,** so
   that each shows real-number distributivity as its reason.
2. **The written-out sum is the definition of `mul`, and `mul_table` is the theorem.**
   This replaced his earlier answer that `mul` stay a table, which the agent had
   recommended by counting the theorems a change would touch.
3. **The order of the terms is free.** The product is to be *explained* by grade parts
   before distribution (`tasks/book-geometric-product-by-grades-then-distribution.md`,
   `tasks/archive/2026/12/31/lean-chain-shared-links.md`); it need not be *defined* that
   way.

The agent's own choices, for him to overrule:

- **The laws end in `abel`, not `ring`.** `ring` would prove each in one word and hide
  the reason. `abel` reorders sums and knows nothing about `*`, so every fact about `*`
  has to be named above it.
- **`mul_table` is not a `calc`.** Its middle line in `G3` would be 512 products. It is
  one case for each coefficient, under a comment that lists the pairs of blades landing
  there.
- **The basis-product theorems stayed where they were,** below the laws, and none was
  added: the definition's comments show all 16 and 64 pairs. As theorems, `G2` lacks
  `e₁₂*e₁` and `e₁₂*e₂` (and the pairs with `1`); `G3` states 11 of 64.

## What was measured

- The working tree was the scratch copy. With all three algebras converted, 237
  lemma-list elements had been repointed by the script (20 for `G1`, 97 for `G2`, 120
  for `G3`) and 2 proofs of the library failed, `versor_mul_project_eq` and
  `versor_mul_reject_comm`, both at `congr 1`, which tried `rfl` on two 64-term
  products. `refine congrArg (smul _) ?_` repaired both.
- Build times did not change beyond the noise of one run: `G3.lean` 6.1 s before and 5.7
  s after, `GnG2G3.lean` 8.3 s and 7.8 s.
- The axioms gate took 91 s because it rebuilt the list of module names for every
  constant of Mathlib. Read once, it takes 4 s, with the same result (`2c1b8fef`).

## Milestones

1. The oracle prints the term list, and the repair was measured as mechanical:
   `07aff49e`.
2. `G1`: `2f99c6b9`.
3. `G2`, with `toG2_mul`: `c0471a05`.
4. `G3`, with `toG3_mul`: `f6c62401`.
5. The laws of the product: `0b84a1c6`.
6. The documents: `6d291c9c`.
7. This record, and the documents read through in one voice.

The codemod, `unroll_mul.py`, is in the history at `07aff49e`, under
`tasks/adhoc/lean-mul-as-the-sum-over-basis-blades/`.
