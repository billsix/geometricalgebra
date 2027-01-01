# Lean: for each theorem about vectors, is the dot product or the scalar product meant?

**Status:** in progress (go-ahead: William Emerison Six <billsix@gmail.com>, 2027-01-01;
an investigation, it changes no theorem)

**Priority:** 6

**Difficulty:** 5

**Created:** 2026-12-31

**Source:** the maintainer's request (William Emerison Six <billsix@gmail.com>,
2026-12-31), after answer 6 of
`tasks/archive/2026/12/31/lean-g1-g2-g3-products-defined-as-gn-is.md`

**Depends on:** `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md` (done
2026-12-31: it renamed what was `dot` to `scalarProduct` and added `inner` and the new
`dot`)

## BLUF

After the rename, about 181 theorems say `scalarProduct a b` where they said `dot a b`.
That was the cheap, proof-preserving choice "for now". Most are about two vectors, where
the two operations agree in value and differ in type: `scalarProduct` gives a real
number, `dot` (Hestenes' inner product) gives a multivector. This task decides, theorem
by theorem, which operation the statement means, and ends with a table, a recommendation
and follow-on tasks. Done when the maintainer has the table and has answered its
questions.

## Context

Read first:

- `src/gacalc/base.py`: `dot`, `inner_product`, `scalar_product`.
- `CLAUDE.md`, "Dot product for vectors, scalar product only where it is meant": in
  Python a number from two vectors is written `a.dot(b).scalar_part()`, and
  `scalar_product` is used only where Hestenes defines a result with it.
- `proofs/GacalcProofs/G2.lean`, `G3.lean`, `Gn.lean` after the rename: `scalarProduct`,
  `inner`, `dot`, `inner_vec`.
- `tasks/reference/lean-python-notebook-workflow.md`: the `twin:` tags that pair a Lean
  theorem with its Python test and notebook.
- `tasks/reference/lean-ga-proof-architecture.md`, "Coordinates only when needed", and
  `CLAUDE.md`, "Presenting to students: prefer sine/cosine over dot/wedge".

The difficulty is the type. Python's rule reads the number out of the multivector with
`.scalar_part()`. A Lean statement such as `scalarProduct a b = 0` (perpendicular) has
three candidate forms:

- (i) left as it is, with `scalarProduct`;
- (ii) `dot a b = zero`, an equation between multivectors;
- (iii) `(dot a b).s = 0`, the number read out, as the Python twin writes it.

Each of (ii) and (iii) is one rewrite with `inner_vec` away from (i), given `IsVector`
hypotheses. A theorem that today holds for all multivectors (it has no `IsVector`
hypothesis) would gain hypotheses under (ii) or (iii), or stop being true.

**The test for each theorem is what the book's page says to the student.** The proofs
are drafts of the book's proofs (`tasks/reference/lean-for-gacalc.md`, "What these
proofs are for"). Where the page writes `a · b`, the Lean statement should say `dot`,
whatever a rewrite costs; where Hestenes and the page write the scalar product,
`scalarProduct`.

## What to investigate

1. **List them.** Every theorem that mentions `scalarProduct`, with its file, whether
   its operands are known vectors (an `IsVector` hypothesis, a `vec` literal, a
   `Frame`), and whether it unfolds the definition or only uses lemmas about it. Save
   the discovery command and its output under `tasks/adhoc/`.
2. **Classify each** by what the statement means, from three sources: its Python twin
   (does the test or notebook write `dot(...).scalar_part()` or `scalar_product`?), the
   book page that cites it, and Hestenes (does he define the result with `∗`, eq. 1.44,
   or with `·`?). Classes: the dot product of two vectors is meant; the scalar product
   is meant (norms, `normSq`, a definition Hestenes writes with `∗`); true for all
   multivectors and used that way; undecided.
3. **Build one of each form** in a scratch file for a small sample (a perpendicularity
   lemma, a norm, a reciprocal-frame identity from `ReciprocalFrame3D.lean`, the file
   with the most uses): forms (ii) and (iii), with the proof. Record what each proof
   costs and how the statement reads next to its book page.
4. **Downstream.** Which theorems feed a real-number computation (`field_simp`,
   `Real.sqrt`, an angle) where a multivector-valued `dot` would have to be read back
   out on every line.
5. **The primitives.** Whether `normSq`, `cos_between` and the like are defined through
   `scalarProduct` (with the reverse, as Hestenes does) or should name `dot`.

## Deliverable

A table in `tasks/reference/lean-ga-proof-architecture.md` (theorem, class, recommended
form), counts by class, a recommendation, and follow-on tasks marked
`proposed — needs go-ahead`. No tracked `.lean` file changes.

## Milestones

The milestones of an investigation are findings. Each is recorded under `## Findings`
with its numbers, and ends in a commit.

1. **The inventory.** Every theorem that mentions `scalarProduct`, with its file,
   whether its operands are known vectors and whether it unfolds the definition. Check:
   `bash tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/discover.sh`
   exits 0 and its count of theorems is written here.
2. **Each theorem has a class.** Check: the classifier prints a class for every row of
   the inventory and no row is left without one; the counts by class are written here.
3. **One of each form builds.** Forms (ii) and (iii) for the sample, in
   `tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/DotForms.lean`. It is
   tracked there, outside the `GacalcProofs` library, so that the follow-on tasks can
   read the proofs; no tracked file of `proofs/` changes. Check:
   `make shell-exec CMD="cd proofs && lake env lean ../tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/DotForms.lean"`
   prints nothing from Lean and exits 0.
4. **Downstream uses and the primitives** are read and recorded. Check: the counts are
   written here.
5. **The table.** `tasks/reference/lean-ga-proof-architecture.md` holds the table, the
   counts and the recommendation, and the follow-on tasks exist. Check: the format gate,
   and `python tools/check_lean_arch_doc_names.py` reports no stale name.

The task stays open after milestone 5 until its closing questions are answered.

## Findings

### 1. The inventory (2027-01-01)

`bash tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/discover.sh` writes
`data/mentions.txt` (the `git grep`) and `data/inventory.tsv` (one row per declaration,
from `inventory.py`) beside itself.

- 746 lines of `proofs/GacalcProofs/*.lean` mention `scalarProduct`, in 267
  declarations: 250 theorems and 17 definitions.
- **166 theorems have `scalarProduct` in their statement.** These are the ones to
  classify. (The BLUF's "about 181" counted lines of statements.) The other 84 theorems
  and the 17 definitions mention it only in a proof or a body.
- Of the 166: 109 carry at least one `IsVector` hypothesis, 68 have a proof that unfolds
  the definition (the bare word in a `simp only` list), and 33 carry a `twin:` tag.
- By file: `ReciprocalFrame3D` 22, `G2` 16, `G3` 16, `Gn` 15, `ReciprocalFrame2D` 12,
  `Sandwich` 8, `GnG2G3` 8, `Projection3D` 7, `MathlibBridge` 6, and 20 more files with
  5 or fewer.
- The statements hold 294 applications `scalarProduct X Y`. By how the number is used:
  195 as a number in arithmetic, 82 compared with 0, and 17 made a multivector again
  (`scalar (scalarProduct a b)`).
- **An operand that is a vector with no theorem saying so:** `reject`, `proj_plane`,
  `comb`, `segmentMidpoint`, `rotPlane`, `rotateFromToProj` and `rotorSandwich` have no
  `isVector_` theorem; the proofs that need the fact derive it inline
  (`have hr : IsVector (reject a b) := …`, eight times). 33 operands are of this kind.
  Form (ii) or (iii) needs `IsVector` for both operands to rewrite with `inner_vec`, so
  those forms need these theorems first.

### 2. A class for each theorem (2027-01-01)

`python3 tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/classify.py`
reads the inventory and writes `data/classification.tsv` and `data/classification.md`.
All 166 have a class; none is undecided.

| Class | Theorems | How it is recognized |
| -- | -- | -- |
| The dot product of two vectors is meant | 74 | every operand of every use is a vector by a hypothesis, a `vec` literal or an operation with an `isVector_` theorem |
| The dot product of two vectors, one with no theorem that it is a vector | 16 | the same, and an operand is `reject …`, `proj_plane …`, `comb …` or one of the other four of finding 1 |
| About vectors, stated with no vector hypothesis | 29 | an operand is a variable with no `IsVector` hypothesis: the statement is true for all multivectors and its page is about vectors |
| A law of the scalar product, for all multivectors | 21 | `scalarProduct_comm` and the six `_add`/`_sub`/`_smul` laws, in `G2`, `G3` and `Gn` |
| The link between the two products | 15 | `inner_vec`, `scalarProduct_vec`, `scalarProduct_coords`, and the two against Mathlib's inner product |
| The scalar product is meant | 11 | an operand is a product or a reverse (`scalarProduct (mul R X) (reverse R)`), or the theorem is about the operation on any multivector (`toG2_scalarProduct`, `scalarProduct_eq_rVectorPart_zero`, `normSq_eq_scalarProduct_reverse`) |

The three sources the task names, as read:

- **Python twins.** 33 of the 166 carry a `twin:` tag. In the 40 lines after each Python
  tag, 11 write `.dot(`, 3 write both `.dot(` and `scalar_product(`, and 19 write
  neither (they call the named operation: `project`, `reject`, `reciprocal_frame`). None
  writes `scalar_product` alone. Across `src`, `tests` and `notebooks`,
  `.dot(…).scalar_part()` appears 110 times and `scalar_product(` 19 times, 8 of those
  in its own definition and doctests.
- **Book pages.** 45 of the 166 are named on a page of `book/docs/`. Every one of those
  pages writes the product of two vectors with `\cdot`; perpendicular is
  `\vec{\mathbf{u}} \cdot \vec{\mathbf{v}} = 0` (`orthogonal.rst`, `projection.rst`).
- **Hestenes.** The scalar product `A ∗ B` (eq. 1.44) enters with the reverse, as in the
  magnitude `|A|² = A† ∗ A`. That is the 11 of the last row and no other. For two
  vectors he writes `a · b` (eq. 1.1 to 1.8).

So the three sources agree, and the class follows from the operands: where both are
vectors, the dot product is meant.

### 3. One of each form, built (2027-01-01)

`tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/DotForms.lean` restates a
sample in `G3` and Lean accepts all of it: 16 theorems, each proved from its form-(i)
original, so each proof is what the restatement costs on top of the proof that exists.

**Three links carry every restatement**, and none is in the library yet:

| Link | Statement | Proof |
| -- | -- | -- |
| `dot_vec` | `dot a b = scalar (scalarProduct a b)` | `inner_vec`, under the name `dot` |
| `dot_s_vec` | `(dot a b).s = scalarProduct a b` | `rw [dot_vec ha hb]; rfl` |
| `dot_eq_zero_iff` | `dot a b = zero ↔ scalarProduct a b = 0` | six lines |

What each sampled statement cost:

| Original | Form (ii) | Form (iii) |
| -- | -- | -- |
| `mul_eq_scalarProduct_add_wedge`, the split | `mul a b = add (dot a b) (wedge a b)`; one rewrite. It reads as the page and as H&S eq. 1.8 | `add (scalar (dot a b).s) (wedge a b)`; one rewrite, and it still wraps the number, so no gain |
| `mul_eq_wedge_of_perp`, `normSq_add_of_perp`: perpendicular as a hypothesis | `(h : dot a b = zero)`; `(dot_eq_zero_iff ha hb).mp h` at the use | `(h : (dot a b).s = 0)`; one `rw … at h` |
| `cross_perp_left_scalarProduct`: perpendicular as the conclusion | `dot (cross a b) a = zero`; one `.mpr`, and it needs `isVector_cross` | `(dot (cross a b) a).s = 0`; one rewrite, and the same `isVector_cross` |
| `scalarProduct_self_vec_eq_normSq`, a norm | `dot a a = scalar (normSq a)`; two rewrites | `(dot a a).s = normSq a`; one rewrite |
| `scalarProduct_recip_kronecker`, first row | `dot a¹ a₁ = one ∧ dot a¹ a₂ = zero ∧ …`; six rewrites and `rfl` | `(dot a¹ a₁).s = 1 ∧ …`; three rewrites |
| `reconstruct`, eq. 3.4 | cannot be stated: `comb` takes numbers | `comb a1 a2 a3 (dot a¹ y).s (dot a² y).s (dot a³ y).s = y`; three rewrites |
| `recip1_eq_normal_div` | hypotheses `dot m a2 = zero`, `dot m a1 ≠ zero`; the conclusion divides by `(dot m a1).s`, so one statement holds both forms | all in one form; four rewrites |

What the sample shows:

- **Neither form costs more than one rewrite for each use**, given `IsVector` for both
  operands. No proof had to be redone.
- **Form (ii) cannot state a number used in arithmetic** (a coordinate, a divisor, a
  cosine). Those statements need form (iii) or stay in form (i).
- **Form (iii) is no gain where the number is made a multivector again.** The split
  reads as the page only in form (ii).
- **Both forms need `IsVector` for both operands** where form (i) needs nothing. For an
  operand such as `cross a b` the restated theorem calls `isVector_cross`; for the seven
  operations of finding 1 that theorem does not exist yet.

### 4. Downstream uses and the primitives (2027-01-01)

**Where the number feeds real arithmetic.** Of the 166 theorems
(`python3 tasks/adhoc/lean-dot-or-scalar-product-in-each-vector-theorem/downstream.py`,
which matches words in each declaration):

- 114 use the product as a number at least once (a coordinate, a factor, a divisor, a
  term of a sum); 30 of them divide in the statement, 18 take a magnitude or a square
  root, 6 state a cosine.
- 34 proofs call `field_simp`, and 26 of those are among the 114. 9 proofs `generalize`
  the number to a letter before they compute.
- In those proofs a multivector-valued `dot` would be read back out on every line. Form
  (iii) avoids that in one step: `rw [dot_s_vec ha hb]` turns the statement into form
  (i) and the proof that exists runs unchanged (`recip1_eq_normal_div_iii` in the
  sample).

**The definitions that use the product.** Seven names, 13 definitions with their `G2`
and `G3` copies: `cos_between` (`Trig.lean`), `proj` (`Projection2D`, `Projection3D`),
and the reciprocal frame's `frameMap`, `invReciprocal`, `peelLast`, `peelMid` and
`peelFirst`. Every one takes the product of two vectors as a number.

- `cos_between a b` is `scalarProduct a b / (magnitude a * magnitude b)`. Its doc
  comment says "from the inner product", and the page writes `a · b`. It is a definition
  about two vectors written with the scalar product.
- `proj` is rewritten by
  `tasks/archive/2027/01/01/lean-g2-g3-operations-as-the-general-formula.md`, as
  `mul (inner b a) (inverse a)`.
- `normSq a` is `(mul a (reverse a)).s`, and `magnitude` its root. They are written with
  neither name. Hestenes defines the magnitude with the scalar product and the reverse
  (eq. 1.44 and 1.45), `normSq_eq_scalarProduct_reverse` says so by `rfl`, and it holds
  for every multivector. Nothing to change.
- In `Gn`, `normSq A` is `(reverse A * A) ∅`, with the factors in the other order; the
  bridges `toG2_normSq` and `toG3_normSq` cover it.

**`Gn.scalarProduct_comm` is stated for two vectors**, with `IsVector` hypotheses, while
`G2.scalarProduct_comm` and `G3.scalarProduct_comm` hold for all multivectors. It is the
one law of the 21 that is narrower than its name.

## Open questions

None until the investigation reports. It will end with at least: which of forms (i),
(ii) and (iii) is the house form for a statement about two vectors.

One carried here from `tasks/archive/2026/12/31/lean-inner-product-in-g2-g3.md`, which
raised it and did not answer it: `Gn.wedge` is defined for two vectors only
(`gradePart 2 (a * b)`), while `Gn.outer` is the general operation, as `Gn.inner` is for
the name `dot`. Should `Gn.wedge` be made a spelling of `Gn.outer`, as `Gn.dot` was made
a spelling of `Gn.inner`? In `G1`, `G2` and `G3` `wedge` already is the general
operation.
