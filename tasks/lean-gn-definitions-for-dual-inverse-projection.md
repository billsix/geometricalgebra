# Lean: define the dual, inverse, projection, rejection, reflection and sandwich in `Gn`

**Status:** approved in direction (William Emerison Six <billsix@gmail.com>,
2026-12-31), not started; each operation is a step of its own

**Priority:** 6

**Difficulty:** 7

**Created:** 2026-12-31

**Source:** `tasks/archive/2026/12/31/lean-one-step-chain-from-gn-to-coordinates.md`,
"Decisions", answer 6

**Depends on:** `tasks/archive/2026/12/31/lean-chain-shared-links.md`,
`tasks/archive/2026/12/31/lean-bridges-from-gn-for-all-grades-and-g1.md`,
`tasks/archive/2026/12/31/lean-chains-grade-part-outer-wedge-dot.md` (the first chains,
which set the pattern)

## BLUF

Six results are stated in `G2` and `G3` and have no statement in `Gn`, so a chain for
them cannot start from the symbolic algebra. Define each in `Gn`, state the bridge to
`G2` and `G3`, and write the chain from the `Gn` definition to the coordinate formula.
One operation at a time, each ending in a commit. Done when all six have a `Gn`
definition, the two bridges and a chain for `n = 2` and `n = 3`, and `make lean` passes.

## Context

Read first: `tasks/reference/lean-one-step-proof-chains.md` (the rule, and the table
"Which results can have a chain", whose blocked rows these are);
`tasks/reference/lean-ga-proof-architecture.md`, "How each definition is written,
against `Gn`"; `tasks/lean-theorems-left-unstated-2026-12-19.md` (it lists `dual` for
general `n`); `src/gacalc/base.py` for how Python defines each (`dual`, `inverse`,
`project`, `reject`, `reflect`, the versor sandwich), with its Hestenes citation;
`CLAUDE.md`, "Assessment / known issues" (the inverse is scoped to blades and versors).

The rule this serves: a definition in `G2` or `G3` is the general formula with the
grades filled in, and a theorem proves it equal to coordinates
(`tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`, "The rule").

Nothing here was built or measured. The order below is by how little each needs.

## Steps

1. **The sandwich**, `R * A * reverse R`: a definition by operations `Gn` has. Bridge:
   `toG2_mul` and `toG2_reverse`.
2. **The inverse of a vector**, `a / (a * a)`, then of a blade or versor,
   `reverse A / |A|²`, with the hypothesis that `|A|² ≠ 0`. Not the general inverse.
3. **Reflection** in a vector, from the product and the inverse.
4. **Projection and rejection** of a vector on a vector, `(a · b) * b⁻¹` and
   `(a ∧ b) * b⁻¹`, then onto a blade if `G3`'s `project_onto` is to be reached.
5. **The dual**, `A * I⁻¹` with `I = e univ`.

For each: the `Gn` definition with its page in Hestenes; `toG2_…` and `toG3_…`; whether
the `G2`/`G3` definition should itself be rewritten as the general formula with the
grades filled in, with a `_table` theorem (ask the maintainer per operation: the
narrower definitions were left alone on 2026-12-31, and this would reopen that for the
operation at hand); the chain.

## Open questions

1. When an operation here gets a `Gn` definition, should its `G2`/`G3` definition (a)
   stay as it is, tied by the bridge, or (b) be rewritten as the general formula with a
   `_table` theorem? Recommended: (a) until the first two are done, then decide from
   what they cost.

## Not in this task

The general multivector inverse (`GeneralInverse.lean`); any change to the Python.
