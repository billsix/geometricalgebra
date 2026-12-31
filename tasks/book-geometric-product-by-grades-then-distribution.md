# Book: explain the geometric product by grade parts first, then distribution

**Status:** the 𝒢₂ page and notebook are drafted (2026-12-31); waiting for the
maintainer's revision (William Emerison Six <billsix@gmail.com>). The 𝒢₃ page is owed.

**Priority:** 5

**Difficulty:** 4

**Created:** 2026-12-31

**Depends on:** `tasks/archive/2026/12/31/lean-chain-shared-links.md` (the two Lean
theorems the page cites),
`tasks/archive/2026/12/31/lean-mul-as-the-sum-over-basis-blades.md`

## BLUF

The maintainer wants the book's prose to explain the geometric product in 𝒢₂, and later
in 𝒢₃, in this order: write each factor as the sum of its grade parts, distribute the
product over those sums, and only then work out each piece. Done when the 𝒢₂ page and
its notebook teach it that way, each step citing its Lean theorem, and the checklist
below passes; the 𝒢₃ page follows when Part II's page is written.

## Context

- **His words:** "in the book's prose, I want to explain the geometric product for g2
  (and later for g3) by doing the grade decomposition before the distribution."
- **Why:** `CLAUDE.md`, "What the Lean proofs are for". The decomposition (Hestenes and
  Sobczyk p. 3, eq. 1.9) is what makes the general product something a student can break
  down, and it is the same first step the inner and outer products take.
- **What the page said before the draft.** `book/docs/defining-g2.rst`, "Multiplying",
  distributed over basis blades first and mentioned the kinds of product afterward, as a
  consequence; it never wrote an element as the sum of its parts.
- **The Lean twins:** `eq_sum_rVectorPart`, `mul_eq_sum_rVectorPart_mul` and `mul_table`
  in `proofs/GacalcProofs/G2.lean`.
- **Rules for a page and its notebook:** `tasks/reference/book-outline.md`,
  `tasks/reference/book-notebook-teaching-style.md`,
  `tasks/reference/math-notation-for-readers.md`, `CLAUDE.md` ("Book: one name per
  operation…", "Every piece of math comes in three forms").

## Decision (William Emerison Six <billsix@gmail.com>, 2026-12-31)

**The agent drafts the page section and the notebook, and the maintainer revises.** The
draft is written once the Lean theorems it cites exist, is staged or committed as a
draft, and is not called done until he has read it; the checklist below is run on the
draft and again after his revision.

## The explanation, in order

For 𝒢₂, with `A = α + a + β * e_1 * e_2` (a scalar, a vector, a bivector):

1. **Every element is the sum of its grade parts.** State it in "The algebra and its
   pieces", as a labeled equation, with the bracket notation `⟨A⟩_r`. (`dual.rst`
   introduces `⟨X⟩₀` later; that page then cites this one.)
2. **The product distributes over those sums:** three parts times three parts is nine
   products, written as a 3 by 3 table: scalar, vector and bivector down the side and
   across the top.
3. **Each of the nine is a kind the reader can name,** which is the page's present last
   paragraph moved up to do the organizing: scalar times anything scales it; vector
   times vector is a scalar plus a bivector; vector times bivector is a vector, turned a
   quarter turn; bivector times bivector is a scalar.
4. **Inside one cell, distribute again, over the basis,** and clean up with the three
   rules the page has now. The sixteen products of basis blades are these nine cells
   opened up (1 + 2 + 1 + 2 + 4 + 2 + 1 + 2 + 1).
5. **Collect by blade:** the coordinate formula, which is what gacalc's `G` computes.

For 𝒢₃ the table is 4 by 4, sixteen cells holding sixty-four basis products.

## Checklist (the check for "done")

- The decomposition is a labeled equation before any product is expanded, and the
  expansion cites it with `:eq:`.
- The nine-cell table comes before any product of basis blades.
- Every step names its Lean theorem, and the page, the notebook and the Lean carry the
  same `twin:` comments.
- The notebook shows the nine products of grade parts (with `r_vector_part`) and their
  sum equal to `A * B`, by `show_equal`, with symbolic coefficients, before the
  `show_mult` table over basis blades.
- `book/docs/proof-dependencies.dot` has the new edges
  (`python tools/check_proof_graph.py`).
- `make docs` builds, with no overflow reported.
- The 𝒢₃ page is either written the same way or named here as still owed.

## The draft (2026-12-31)

In `book/docs/defining-g2.rst`: the decomposition (`eq-g2-grade-parts`) at the end of
"The algebra and its pieces"; then "Multiplying" as the nine parts
(`eq-g2-product-by-grades`), the 3 by 3 table of kinds, the three rules inside one part
with the vector times a vector worked out (`eq-g2-vector-times-vector`), and the whole
product blade by blade (`eq-g2-product-table`). `notebooks/defining-g2.py` follows the
same order: the grade parts moved up to stand before addition, then each of the nine
products in a cell of its own, their sum equal to `A * B`, and the `show_mult` table of
all sixteen. The graph has two new results, `grade_parts` and `product_by_grades`.

**For the maintainer to look at while revising:**

- The notebook's later section "What kind is a product?" now repeats part of what the
  nine cells show. It was left alone, since it teaches the types; it could be cut.
- The page's order was chosen to match the notebook's: grades, adding, multiplying.

**Still owed:** the 𝒢₃ page. `book/docs/three-dimensions.rst` is a placeholder, so there
is no page to put the 4 by 4 table on yet.
