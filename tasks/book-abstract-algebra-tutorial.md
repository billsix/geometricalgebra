# Book: a short abstract algebra tutorial, from what the Lean proofs use

**Status:** in progress on the branch `book-algebra-and-swapping-pages` (go-ahead:
William Emerison Six <billsix@gmail.com>, 2027-01-02); milestones 1 to 3 are reached

**Not blocked any more:** github.com/billsix/impo builds Judson's *Abstract Algebra:
Theory and Applications*
(`tasks/archive/impo/2027/01/01/add-judson-abstract-algebra-book.md` there).

**Priority:** 8

**Difficulty:** 5

**Created:** 2027-01-01 (asked for by William Emerison Six <billsix@gmail.com>)

## BLUF

The Lean proofs rest on abstract algebra (abelian groups, rings, modules, algebras) that
the book never explains. Determine from the proofs exactly which notions are used and
where, decide which of them a reader needs, and write a short tutorial near the start of
the book that teaches those and no more, citing an open textbook. Done means a reference
document that lists each notion with the declarations using it, the outline approved by
the maintainer, and the tutorial in the book with its citations.

## Context

**The open book.** The candidate the maintainer named is Judson's *Abstract Algebra:
Theory and Applications*
(https://judsonbooks.org/abstract-algebra-theory-and-applications/; source
https://github.com/twjudson/aata, PreTeXt, GNU Free Documentation License). It exists
and its source is public, so it is the book to cite, and impo builds it first. Its
chapters that bear on this are Groups, Rings, Vector Spaces, Homomorphisms, Isomorphisms
and Permutation Groups. Two others were compared
(`tasks/reference/abstract-algebra-in-the-proofs.md`, "Open textbooks"). The maintainer
also owns a Dover book on the subject, the fallback for anything no open book covers.

**Licenses.** This book may cite and link to Judson freely. Copying his text or figures
would bring the GFDL's conditions with it, so the tutorial is in our own words.

**A first look at the proofs** (2027-01-01, a text search over `proofs/GacalcProofs/`,
not yet the full scan that step 1 asks for):

- **Named structures are only on `Gn`.** `Gn.lean` gives it `AddCommGroup`, `Module ℝ`,
  `Ring` and `Algebra ℝ` instances. `G1`, `G2` and `G3` have no instances: the same laws
  are theorems there (`add_comm`, `mul_assoc`, `mul_add`), which makes them the natural
  worked example of "these laws are what a ring is".
- **Linear maps and homomorphisms of algebras** are in `GnMathlibBridge.lean`:
  `vecLinear` (`→ₗ[ℝ]`) and `ofClifford` (`→ₐ[ℝ]`), from Mathlib's `CliffordAlgebra` of
  a quadratic form.
- **Subspaces:** `Submodule.span`, in `GnWedgeList.lean` (the height over a list of
  vectors).
- **Tactics that stand for a structure's laws:** `ring` (a commutative ring, here the
  real numbers; 620 uses in 40 files), `field_simp` (a field; 143 in 25), `abel` (an
  abelian group; 24 in 6), `module` (53 in 10), `noncomm_ring` (4 in 3). A reader meets
  these on nearly every page of the proofs.
- **Used without being named:** no file says `Group`, `Quotient` or `Ideal`. But nonzero
  even versors of 𝒢₂ and 𝒢₃ multiply and have inverses (`G3.inverse_mul`,
  `G3.sandwich_comp`), which is a group, and the tutorial may want to say so.

Read also: `tasks/reference/algebra-teaching-order.md`,
`tasks/reference/teaching-order-and-dependencies.md` and
`tasks/reference/lean-for-gacalc.md` (what the proofs' notation is explained to mean
today).

## Milestones

1. **The survey is written:** `tasks/reference/abstract-algebra-in-the-proofs.md` has a
   row for each notion, with where it is used, an example and a verdict. Check:
   `bash tasks/adhoc/book-abstract-algebra-tutorial/discover.sh` prints the counts it
   gives.
2. **The source is chosen and outlined:** `tasks/sources/judson-aata.toml`. Check:
   `/source-coverage judson-aata` reads it with no problem line.
3. **The maintainer has approved the outline** below (William Emerison Six
   <billsix@gmail.com>, 2027-01-02).
4. **The first page is in the book,** tagged with `covers:`. Check: `make docs` builds
   it and `python tools/check_proof_graph.py` exits 0.
5. **The second page is in the book.** Check: the same.
6. **One voice:** this document as a done-record.

Milestones 1 and 2 are committed together, since the survey's verdicts decide what the
outline holds.

## The outline, approved

**Page 1, "The Laws of Adding and Multiplying,"** in Part I after `multiplication`.
About a page and a half, no Lean, with numbers and high-school examples only, since the
plane's product comes later:

1. The laws of `+` on numbers: grouping, order, 0, opposites. A set with them is an
   **abelian group**. Example: the integers; then steps along a line.
2. The laws of `*`: grouping, 1, and multiplying out. With those of `+`, a **ring**.
   Examples: the integers, polynomials.
3. Order is a separate law: a ring may be **commutative** or not. Example: put on socks,
   then shoes. The plane's product will give up this law and keep the others.
4. Dividing is a separate law too: a ring in which every number but 0 has an inverse,
   and order does not matter, is a **field**. Examples: the fractions and the real
   numbers are, the integers are not.
5. A table of the laws, with a column to fill in for the plane's product, which
   `defining-g2` then fills.

It cites Judson 3.2, 16.1 and 16.2.

**Page 2, "The Structures Behind the Proofs,"** in the reference part, before
`proof-dependencies`. About two pages, for a reader who opens the Lean files:

1. The plane's algebra is a ring, each law with its theorem in `G2.lean`, and not a
   commutative one. `(1 + e_1) * (1 - e_1) = 0` shows that it is not like the numbers.
2. Numbers times multivectors: a vector space, and with the product an **algebra** over
   the real numbers.
3. Span, basis and dimension, for the height of a box and the 2ⁿ blades.
4. Maps that keep the operations: linear maps and homomorphisms, for "this is Mathlib's
   Clifford algebra".
5. The rotations as a group: the nonzero even versors multiply and have inverses.
6. What `ring`, `field_simp`, `abel`, `module` and `noncomm_ring` each assume.

It cites Judson 3.2, 11.1, 16.3 and 20.1 to 20.3.

The Dover book is not needed: Judson covers every notion of page 1, and the one thing it
does not define, an algebra over the real numbers, takes a sentence.

## Decisions

- The tutorial is one short page on the laws of addition and multiplication at the start
  of the book; modules, algebras and homomorphisms go to a second page beside the proofs
  (William Emerison Six <billsix@gmail.com>, 2027-01-02).
- The outline is approved: page 1 after `multiplication` in Part I, page 2 in the
  reference part before `proof-dependencies` (William Emerison Six <billsix@gmail.com>,
  2027-01-02).
