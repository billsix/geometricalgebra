# Book: a short abstract algebra tutorial, from what the Lean proofs use

**Status:** blocked

**Blocked on:** github.com/billsix/impo builds Judson's *Abstract Algebra: Theory and
Applications* (its `tasks/add-judson-abstract-algebra-book.md` is done)

**Recheck:** in a checkout of github.com/billsix/impo,
`ls tasks/archive/impo/*/*/*/add-judson-abstract-algebra-book.md` prints a path once
that task is archived

**Priority:** 8 (blocked)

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
Theory and Applications* (https://judsonbooks.org/aata/; source
https://github.com/twjudson/aata, PreTeXt, GNU Free Documentation License). It exists
and its source is public, so it is the book to cite, and impo builds it first. Its
chapters that bear on this are Groups, Rings, Vector Spaces, Homomorphisms, Isomorphisms
and Permutation Groups. Other open books were not searched for yet (plan, step 3). The
maintainer also owns a Dover book on the subject, the fallback for anything no open book
covers.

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

## Plan

1. **The scan.** For every file of `proofs/GacalcProofs/`: each Mathlib structure or
   class, each homomorphism, each law cited by name and each tactic above, with the
   declarations that use it. Save the commands as
   `tasks/adhoc/book-abstract-algebra-tutorial/discover.sh`. Include what is used and
   not named.
2. **The reference document,** `tasks/reference/abstract-algebra-in-the-proofs.md`: one
   row per notion, with where it is used, an example from the algebra, and a verdict
   (teach, mention, or leave to the citation) with its reason.
3. **The sources:** look for other open textbooks, compare their coverage of the "teach"
   rows with Judson's, and record the section of each to cite. Outline Judson's relevant
   sections in `tasks/sources/` (key `judson-aata`).
4. **The outline goes to the maintainer** before any page is written.
5. **The tutorial,** in the place the outline gives it, tagged with `covers:`.

## Open questions

1. Which Dover book is it (author and title)? It is needed only for a notion that no
   open book covers; *A Book of Abstract Algebra* by Charles C. Pinter is a guess.
2. Who is the tutorial for: (a) a reader of the whole book, so it comes before the
   algebra is introduced, or (b) a reader of the proofs, so it comes before the first
   page that shows Lean? The maintainer asked for the beginning of the book. The
   recommendation is to keep it there, as one short page on the laws of addition and
   multiplication, and to leave modules, algebras and homomorphisms to a second page
   beside the proofs, since the first pages assume only school algebra.
