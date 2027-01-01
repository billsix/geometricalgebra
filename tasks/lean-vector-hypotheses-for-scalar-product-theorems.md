# Lean: vector hypotheses for 21 theorems about vectors that have none

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01)

**Priority:** 7

**Difficulty:** 4

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5; `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"

**Depends on:** the answer to question 3 of
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`

## BLUF

21 theorems stated with `scalarProduct` are about vectors on their pages and carry no
`IsVector` hypothesis on an operand: each is true for all multivectors as stated, so it
cannot be restated with `dot`. Decide each one: gain the hypotheses, or stay. Done when
each of the 21 has a recorded decision, those that gain hypotheses build, and the table
is regenerated.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors" and "Hypotheses: what each kind is for, and how to decide".

The 21, from `tasks/reference/lean-scalar-product-statements.md` (class "about vectors,
stated with no vector hypothesis"):

- `Gn.scalarProduct_eq_magnitude_mul_cos`, `Gn.scalarProduct_eq_zero_of_mem_span`
- `G2.rotPlane_preserves_scalarProduct`, `G3.rotXY_preserves_scalarProduct`,
  `G3.rotXZ_preserves_scalarProduct`
- `G2.coord1_of_perp`, `G2.coord2_of_perp`, `G3.coord1_of_perp`, `G3.coord2_of_perp`,
  `G3.coord3_of_perp`
- `G2.peelLast_eq_coordinate`, `G2.peelFirst_eq_coordinate`,
  `G3.peelLast_eq_coordinate`, `G3.peelMid_eq_coordinate`, `G3.peelFirst_eq_coordinate`
- `G2.rotorSandwich_preserves_scalarProduct`,
  `G3.rotorSandwich_preserves_scalarProduct`, `G2.sandwich_preserves_scalarProduct`,
  `G3.sandwich_preserves_scalarProduct`
- `G2.scalarProduct_eq_zero_of_cos_between`, `G3.scalarProduct_eq_zero_of_cos_between`

The house rule is that a theorem carries only the hypotheses its proof uses ("delete and
rebuild"). A hypothesis added so that the statement can say `dot` is a hypothesis the
proof does not use until the statement changes, so add it in the same commit as the
restatement, never before. The four `preserves` theorems of the sandwich may be meant
for every multivector (the sandwich preserves the scalar product of any two): read the
page and the callers before deciding those.

On 2027-01-01 the `proj` task did this for eight theorems as a side effect of changing a
definition (`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`,
"Statements that changed"); its callers all had vectors already.

## Plan

One work commit: for each theorem, read its callers (`git grep -n <name>`), record the
decision in this document, and for those that change, add the hypotheses and restate in
the form the investigation's question 1 settled. Check:
`make shell-exec CMD="bash proofs/check.sh"` prints `[lean] OK` and exits 0.

## Decisions

1. **A theorem of the 21 gains `IsVector` hypotheses where every caller already has
   vectors;** one that some caller uses on a non-vector keeps form (i) and is listed
   here (William Emerison Six <billsix@gmail.com>, 2027-01-01, taking the
   recommendation; answer 3 of
   `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`).

## Open questions

None.
