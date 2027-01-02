# Lean: restate the theorems about two vectors with `dot`

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-01): `G1`, `G2` and `G3` say `dot`, and return to `scalarProduct` for the number
(decision 5); `Gn` keeps `scalarProduct` (decision 4); five definitions wait on the
question below

**Priority:** 7

**Difficulty:** 6

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5; `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors"

## BLUF

100 theorems stated a fact about two vectors with `scalarProduct`, where the page, the
Python and Hestenes write the dot product. Restate each with `dot`. On 2027-01-01, 85 of
them and 15 more that lacked vector hypotheses are restated and renamed; what is left is
listed under "What is left" and waits on two questions. Done when
`tasks/reference/lean-scalar-product-statements.md`, regenerated, has no row left in the
classes "the dot product of two vectors is meant" and "about vectors, stated with no
vector hypothesis" other than the four sandwich theorems, and the Lean gate passes.

## Context

Read first: `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product in a
statement about two vectors" (the rule, the four links, how a proof reaches the number,
the `isVector_` theorems); `tasks/reference/lean-scalar-product-statements.md` (the
table, and what is left); `CLAUDE.md`, "What the Lean proofs are for".

- **The tools** are in `tasks/adhoc/lean-restate-vector-theorems-with-dot/`.
  `restate.py FILES [--also Q.name] [--skip Q.name]` restates the theorems that
  `data/classification.tsv` classes as "the dot product of two vectors is meant" in the
  named files, and repairs their callers in every Lean file; it skips a theorem already
  restated, prints the uses it leaves "by hand", and leaves a theorem alone when it
  finds no evidence that an operand is a vector. `rename.py` renames the restated
  theorems whose name contains `scalarProduct`, with every mention in the tree.
  `discover.sh` and `classify.py` regenerate `data/`; `classification.md` is the table
  of the reference document. The codemod knows the forms of `G1`, `G2` and `G3`
  (`scalar (…)`, `= 0`, `≠ 0`, a number), not `Gn`'s `scalarProduct a b • 1`.
- **A build finds what a restatement broke:**
  `make shell-exec CMD="cd proofs && lake build --wfail"` stops at the first files that
  fail; repair and repeat.

## Milestones

The check of each is `make shell-exec CMD="bash proofs/check.sh"`: `[lean] OK`, exit 0,
and `python tools/check_one_step_proofs.py` finds no fault.

1. **The algebra files** `G1`, `G2`, `G3`: the split
   `mul a b = add (dot a b) (wedge a b)` and the norm theorems. Commit: `f870576e`.
2. **Projection, rejection, reflection and the natural basis;**
3. **the cross product, the measures and the trigonometric forms;**
4. **the reciprocal frames.** Milestones 2 to 4 were reached together: the codemod
   restates by file and repairs callers across files, so no tree between them built.
   Commits: `b4bc1aec` (55 theorems, 19 files), `a68a9eae` (12 more of the reciprocal
   frames, with the `isVector_` theorems they needed), `9f35eff3` (the 15 that gained
   vector hypotheses,
   `tasks/archive/2027/01/01/lean-vector-hypotheses-for-scalar-product-theorems.md`).
5. **The names.** 31 theorems renamed from `…scalarProduct…` to `…dot…`, with their
   uses, `twin:` tags, book pages, `book/docs/proof-dependencies.dot` and the reference
   documents. Commit: `9b0bc044`. It came before the `Gn` work so that the names the
   pages cite were settled first.
6. **`Gn`, the part a multivector form covers:** `Gn.mul_eq_dot_add_wedge`
   (`a * b = dot a b + wedge a b`), `Gn.dot_is_sym_part`, the link `Gn.dot_vec`. Commit:
   `2a8b1e65`.
7. **`cosine` as Hestenes' cosine** (asked for by the maintainer on 2027-01-01, while
   this task ran): `⟨ã b⟩ / (|a| * |b|)` in `G2`, `G3` and, new, `Gn`; for vectors
   `cosine_vec`; `reverse_sandwich`; `toG2_cosine`, `toG3_cosine`.
8. **What is left** (below), once its questions are answered, and the table regenerated.
9. **One voice:** this document as a done-record, and the reference documents read
   through.

## What is left

- **14 theorems of `Gn`** whose product is a number: `Gn.scalarProduct_self`,
  `Gn.lagrange`, `Gn.abs_scalarProduct_le`, `Gn.mul_add_mul_swap`,
  `Gn.perp_iff_scalarProduct_eq_zero`, `Gn.toG2_mul_of_vectors`,
  `Gn.toG3_mul_of_vectors`, `Gn.project_vec`, `Gn.reject_vec`, `Gn.reflect_vec`,
  `Gn.Dim2.projection_coefficient`, `Gn.Dim3.projection_coefficient`,
  `Gn.perp_mul_wedgeList`, `Gn.exists_span_add_scalarProduct_eq_zero`; and
  `Gn.scalarProduct_eq_magnitude_mul_cos`, `Gn.scalarProduct_eq_zero_of_mem_span` and
  `Gn.cosine_vec`, which also lack a vector hypothesis on one operand. Decision 4.
- **`G3.scalarProduct_reject_plane_reject_line`** (`ReciprocalFrame3D.lean`): the
  evidence that `reject a1 a2` is a vector needs
  `magnitudeSquared_ne_zero_of_wedge_left`, proved in `ProjectionRotation3D.lean`, which
  imports `ReciprocalFrame3D.lean`. Move that theorem down to `G3.lean` or
  `Projection3D.lean`, then run `restate.py ReciprocalFrame3D.lean`.
- **Five definitions** that use `scalarProduct` on what the book takes as vectors:
  `frameMap`, `invReciprocal`, `peelLast`, `peelMid`, `peelFirst`
  (`ReciprocalFrame2D.lean`, `ReciprocalFrame3D.lean`). Each takes any multivector and
  is tied to its `Gn` form for every multivector (`peelCoordinates`, `invPeel`), so
  re-spelling it with `(dot …).s` would change its value off the vectors. Question 1,
  and `tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md`.
- **About 30 wrappers** `((dot_eq_zero_iff …).mp …)` and `.mpr` that the codemod left
  where a proof hands a fact from one restated theorem to another. They are correct;
  where both ends now say `dot`, the pair can be removed by hand.

## Decisions

1. **The house form:** `dot a b` where the product is a multivector or is compared with
   zero, `(dot a b).s` where the number enters arithmetic (William Emerison Six
   <billsix@gmail.com>, 2027-01-01; answer 1 of
   `tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`).

2. **A restated theorem whose name contains `scalarProduct` is renamed to say `dot`,**
   with its `twin:` tags and the book's citations (William Emerison Six
   <billsix@gmail.com>, 2027-01-01; answer 2 of the same).

3. **A definition that takes every multivector of `G2` or `G3` states the formula that
   is right for every multivector; a theorem may be about vectors only** (William
   Emerison Six <billsix@gmail.com>, 2027-01-01, in conversation, about `cosine`).

4. **In `Gn` the number of a product of two vectors is written `scalarProduct a b`,**
   which is well defined, and not `scalarPart (dot a b)`, `dot a b ∅` or another reading
   of the dot product (William Emerison Six <billsix@gmail.com>, 2027-01-01). A
   statement whose product is a multivector or is compared with zero still says `dot`
   (decision 1). So the 14 theorems of `Gn` under "What is left" whose product is a
   number keep their form; of those, one compared with zero is still to be restated with
   `dot`. `G1`, `G2` and `G3` follow (decision 5).

5. **`G1`, `G2` and `G3` write that number as `scalarProduct a b` too,** in place of
   `(dot a b).s`, so that the four algebras read alike (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, taking the recommendation). This replaces the second
   half of decision 1. The names that say `dot` stay, and so does `dot` in a statement
   compared with zero or whose product is a multivector. Not done yet: it comes after
   `tasks/archive/2027/01/01/lean-audit-g1-g2-g3-against-gn.md`, which edits the same
   files, and `CLAUDE.md` and `tasks/reference/lean-ga-proof-architecture.md` ("Dot or
   scalar product in a statement about two vectors") state the old form until then. With
   it, `cosine_vec` of `G2` and `G3` no longer needs its second hypothesis, as
   `Gn.cosine_vec` does not.

Judgment calls made while the maintainer was away, 2027-01-01:

- A sum compared with zero is arithmetic: `|a| * |b| + (dot a b).s ≠ 0`, never a
  comparison of `dot` with `zero`.
- A `have` that names a restated theorem is followed by `rw [link] at`, so the proof
  below it is unchanged.
- The four `sandwich_preserves_scalarProduct` and
  `rotorSandwich_preserves_scalarProduct` theorems keep their form: they hold for any
  two multivectors.
- `Gn.cosine_vec` is stated with `scalarProduct` and a hypothesis on `a` only.

## Open questions

1. For `frameMap`, `invReciprocal` and the peel, which are defined on all of `G2` and
   `G3` with formulas the book gives for vectors: (a) leave them until
   `tasks/archive/2027/01/01/lean-gn-definition-for-each-python-operation.md` decides
   each, or (b) re-spell them now with `(dot …).s`? The recommendation is (a).
