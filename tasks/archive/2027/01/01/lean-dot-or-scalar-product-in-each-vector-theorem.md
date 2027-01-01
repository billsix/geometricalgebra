# Lean: for each theorem about vectors, is the dot product or the scalar product meant?

**Done:** 2027-01-01, on branch
`lean-dot-or-scalar-product-and-proj-as-the-general-formula` (go-ahead and the answers
to its four questions: William Emerison Six <billsix@gmail.com>, 2027-01-01). An
investigation: it changed no theorem.

**Source:** the maintainer's request (William Emerison Six <billsix@gmail.com>,
2026-12-31), after answer 6 of
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`

## What was asked

`scalarProduct a b` is the real number `(mul a b).s` (Hestenes and Sobczyk eq. 1.44),
and `dot a b`, which is `inner a b`, is a multivector (eq. 1.21). For two vectors they
hold the same number (`inner_vec`). The Lean theorems about vectors were stated with
`scalarProduct`. The question was, theorem by theorem, which product is meant, and what
form a statement about two vectors should take:

- **(i)** `scalarProduct a b`, a real number, as the statements were;
- **(ii)** `dot a b`, a multivector;
- **(iii)** `(dot a b).s`, the number read out of the dot product.

## What was found

The numbers are those of the tree the branch left after
`tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md` (that task
ran between the fourth finding and the fifth; before it the theorems counted were 166).

**The inventory.** 743 lines of `proofs/GacalcProofs/*.lean` mentioned `scalarProduct`,
in 267 declarations: 252 theorems and 15 definitions. 168 theorems had it in their
statement, 117 of them with an `IsVector` hypothesis, 68 with a proof that unfolded the
definition, 33 with a `twin:` tag. The statements held 298 applications
`scalarProduct X Y`: 199 used as a number in arithmetic, 82 compared with 0, and 17 made
a multivector again (`scalar (scalarProduct a b)`).

**A class for each theorem:**

| Class | Theorems | How it was recognized |
| -- | -- | -- |
| The dot product of two vectors is meant | 83 | every operand of every use is a vector by a hypothesis, a `vec` literal or an operation with an `isVector_` theorem |
| The same, one operand with no theorem that it is a vector | 17 | an operand is `reject …`, `proj_plane …`, `comb …`, `segmentMidpoint …`, `rotateFromToProj …` or `rotorSandwich …` |
| About vectors, stated with no vector hypothesis | 21 | an operand is a variable with no `IsVector` hypothesis: true for all multivectors as stated, and its page is about vectors |
| A law of the scalar product, for all multivectors | 21 | `scalarProduct_comm` and the six `_add`/`_sub`/`_smul` laws, in `G2`, `G3` and `Gn` |
| The link between the two products | 15 | `inner_vec`, `scalarProduct_vec`, `scalarProduct_coords`, and the two against Mathlib's inner product |
| The scalar product is meant | 11 | an operand is a product or a reverse, or the theorem is about the operation on any multivector |

**The three sources agreed.** Of the 33 Python twins, 11 wrote `.dot(`, 3 wrote both and
19 wrote neither (they call the named operation); none wrote `scalar_product` alone.
Across `src`, `tests` and `notebooks`, `.dot(…).scalar_part()` appeared 110 times and
`scalar_product(` 19 times, 8 of those in its own definition and doctests. The 45
theorems named on a book page were all on pages that write `\cdot`. Hestenes uses the
scalar product `A ∗ B` with the reverse, as in the magnitude, and writes `a · b` for two
vectors (eq. 1.1 to 1.8). So the class follows from the operands: where both are
vectors, the dot product is meant.

**A sample built in both forms.**
`tasks/adhoc/lean-restate-vector-theorems-with-dot/DotForms.lean` restated 8 theorems of
`G3` as 16, each proved from its form-(i) original. Three links carried every
restatement: `dot_vec` (`dot a b = scalar (scalarProduct a b)`), `dot_s_vec`
(`(dot a b).s = scalarProduct a b`) and `dot_eq_zero_iff`. What the sample showed:

- Neither form cost more than one rewrite for each use, given `IsVector` for both
  operands. No proof had to be redone.
- Form (ii) cannot state a number used in arithmetic (a coordinate, a divisor, a
  cosine): `reconstruct` (eq. 3.4) cannot be stated in it, since `comb` takes numbers.
- Form (iii) is no gain where the number is made a multivector again: the split
  `a*b = a·b + a∧b` reads as the page only in form (ii).
- Both forms need `IsVector` for both operands, where form (i) needs nothing.

**Downstream.** 116 of the 168 used the product as a number at least once; 32 divided in
the statement, 18 took a magnitude or a square root, 6 stated a cosine. 34 proofs called
`field_simp` and 9 generalized the number to a letter first. Under form (iii) such a
proof starts with `rw [dot_s_vec ha hb]` and then runs unchanged. Five names of
definitions took the product of two vectors as a number: `cos_between` and the
reciprocal frame's `frameMap`, `invReciprocal` and the `peel` functions. `normSq` and
`magnitude` are written with neither name and needed no change. `Gn.scalarProduct_comm`
was stated for two vectors only, the one law narrower than its name.

## The recommendation, and the decisions

The recommendation: form (ii) where the product is a multivector or is compared with
zero (45 theorems), form (iii) where the number enters arithmetic (43), both, use by
use, in 12, and form (i) for the 47 that are a law, a link or about the scalar product.
The reasons: the page, the Python and Hestenes write the dot product for two vectors;
form (ii) alone would make 116 theorems read the number back out on every line; form
(iii) alone keeps `scalar (dot a b).s` where the page has a bare `a·b`.

The maintainer's answers (William Emerison Six <billsix@gmail.com>, 2027-01-01, each
taking the recommendation):

1. **The house form** for a statement about two vectors is form (ii) where the product
   is a multivector or compared with zero, and form (iii) where the number enters
   arithmetic.
2. **A restated theorem whose name contains `scalarProduct` is renamed** to say `dot`,
   in the commit that restates it, with its `twin:` tags and the book's citations.
3. **The 21 theorems with no vector hypothesis gain `IsVector` hypotheses** where every
   caller already has vectors; one some caller uses on a non-vector keeps form (i) and
   is listed.
4. **`Gn.wedge` becomes a spelling of `Gn.outer`,** as `Gn.dot` is of `Gn.inner`.

The rule is in `tasks/reference/lean-ga-proof-architecture.md`, "Dot or scalar product
in a statement about two vectors"; the table of the 168 is
`tasks/reference/lean-scalar-product-statements.md`. The work went to four tasks:
`tasks/archive/2027/01/01/lean-dot-links-and-missing-vector-theorems.md`,
`tasks/archive/2027/01/01/lean-gn-wedge-as-a-spelling-of-outer.md`,
`tasks/lean-vector-hypotheses-for-scalar-product-theorems.md` and
`tasks/lean-restate-vector-theorems-with-dot.md`.

## The scripts

The inventory (`discover.sh`, `inventory.py`), the classifier (`classify.py`), the
downstream count (`downstream.py`) and the sample (`DotForms.lean`) moved, with their
data, to `tasks/adhoc/lean-restate-vector-theorems-with-dot/`: the restatement task
regenerates the table with them.

## Milestones

The milestones of an investigation are findings; each ended in a commit and passed the
format gate.

1. **The inventory.** Commit: `d6842a48`.
2. **Each theorem has a class.** Commit: `e434ba04`.
3. **One of each form builds** (`lake env lean` on `DotForms.lean`: no output, exit 0).
   Commit: `7e1c00a9`.
4. **Downstream uses and the primitives.** Commit: `41a1b308`.
5. **The table, the counts and the recommendation** in the reference documents, and the
   follow-on tasks. Commit: `6a87337d`.
6. **One voice:** this document as a done-record. Commit: `11cdaf38`.
