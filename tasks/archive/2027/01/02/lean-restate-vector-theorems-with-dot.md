# Lean: the theorems about two vectors say `dot`, and their number is `scalarProduct`

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-01 and 2027-01-02)

**Created:** 2027-01-01

**Source:**
`tasks/archive/2027/01/01/lean-dot-or-scalar-product-in-each-vector-theorem.md`, finding
5

100 theorems stated a fact about two vectors with `scalarProduct`, where the page, the
Python and Hestenes write the dot product. They now say `dot a b` where the product is a
multivector or is compared with zero, and `scalarProduct a b` where the number enters
arithmetic, in `G1`, `G2`, `G3` and `Gn` alike. The rule and the links between the two
are in `tasks/reference/lean-ga-proof-architecture.md` ("Dot or scalar product in a
statement about two vectors"); how the statements stand under it is in
`tasks/reference/lean-scalar-product-statements.md`.

## Milestones

The check of each was `bash proofs/check.sh` (`[lean] OK`, exit 0) and
`python tools/check_one_step_proofs.py` with no fault.

1. **The algebra files** `G1`, `G2`, `G3`: the split
   `mul a b = add (dot a b) (wedge a b)` and the norm theorems. Commit: `f870576e`.
2. **Projection, rejection, reflection and the natural basis;**
3. **the cross product, the measures and the trigonometric forms;**
4. **the reciprocal frames.** Milestones 2 to 4 were reached together, because a
   restatement's callers are in other files. Commits: `b4bc1aec` (55 theorems),
   `a68a9eae` (12 more), `9f35eff3` (the 15 that gained vector hypotheses,
   `tasks/archive/2027/01/01/lean-vector-hypotheses-for-scalar-product-theorems.md`).
5. **The names:** 31 theorems renamed from `…scalarProduct…` to `…dot…`, with their
   uses, `twin:` tags and book pages. Commit: `9b0bc044`.
6. **`Gn`:** `Gn.mul_eq_dot_add_wedge`, `Gn.dot_is_sym_part`, `Gn.dot_vec`. Commit:
   `2a8b1e65`.
7. **`cosine` is Hestenes' cosine,** `⟨ã b⟩ / (|a| * |b|)`, in `G2`, `G3` and `Gn`, with
   `cosine_vec` for vectors.
8. **The number is `scalarProduct a b` in all four algebras,** and the theorems of `Gn`
   that compare the product with zero say `dot`, through `Gn.dot_eq_zero_iff`. Commit:
   `318adbf4`.
9. **One voice:** this record.

## Decisions

1. **A product that is a multivector or is compared with zero is `dot a b`** (William
   Emerison Six <billsix@gmail.com>, 2027-01-01).
2. **The number is `scalarProduct a b`,** which is well defined, and not `(dot a b).s`,
   `scalarPart (dot a b)` or another reading of the dot product (William Emerison Six
   <billsix@gmail.com>, 2027-01-01 for `Gn`, and for `G1`, `G2` and `G3` by taking the
   recommendation). For one day `G1` to `G3` had said `(dot a b).s`.
3. **A restated theorem named for `scalarProduct` is renamed to say `dot`,** with its
   `twin:` tags and the book's citations (William Emerison Six <billsix@gmail.com>,
   2027-01-01).
4. **A definition that takes every multivector states the formula that is right for
   every multivector; a theorem may be about vectors only** (William Emerison Six
   <billsix@gmail.com>, 2027-01-01, about `cosine`). So `frameMap`, `invReciprocal` and
   the peel keep their formulas (the same, 2027-01-02).
5. A sum compared with zero is arithmetic: `|a| * |b| + scalarProduct a b ≠ 0`.
6. The four `sandwich_preserves_scalarProduct` and
   `rotorSandwich_preserves_scalarProduct` theorems keep their form: they hold for any
   two multivectors.

The codemods that made the edits were one-shot, and are in the history of
`tasks/adhoc/lean-restate-vector-theorems-with-dot/` up to commit `318adbf4`.
